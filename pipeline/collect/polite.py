"""Download pages without being a nuisance.

Rules: obey robots.txt, say who we are, wait between requests to one site,
ask "has it changed?" first, and stay away when a site says so.
"""
import time
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

import requests

AGENT = "SocialityArchive"
USER_AGENT = f"{AGENT}/0.1 (student news archive; reads feeds and sitemaps)"
HOST_GAP = 6            # seconds between two requests to one site
ROBOTS_AGE = 24 * 3600  # RFC 9309: don't reuse robots.txt for more than 24 hours
FIRST_PAUSE = 3600      # wait after a 403, 429 or 5xx; doubles each time, up to a day
MAX_BYTES = 15_000_000


class Response:
    def __init__(self, status, content=b"", note="", etag=None, last_modified=None):
        self.status, self.content, self.note = status, content, note
        self.etag, self.last_modified = etag, last_modified


def pause_seconds(retry_after, failures, now):
    """How long to leave a page alone after the site refuses us."""
    wait = min(FIRST_PAUSE * 2 ** (failures - 1), 24 * 3600)
    if retry_after:
        try:
            asked = float(retry_after)
        except ValueError:
            try:
                asked = parsedate_to_datetime(retry_after).timestamp() - now
            except (ValueError, TypeError):
                asked = 0
        wait = max(wait, asked)
    return wait


def site_key(url):
    return "site:" + urlsplit(url).hostname


class PoliteFetcher:
    def __init__(self, store, session=None, clock=time.time, sleep=time.sleep):
        self.store, self.clock, self.sleep = store, clock, sleep
        self.session = session or requests.Session()
        self.session.headers["User-Agent"] = USER_AGENT
        self.last_request = {}
        self.robots = {}

    def _get(self, url, headers=None):
        host = urlsplit(url).hostname
        wait = self.last_request.get(host, 0) + HOST_GAP - self.clock()
        if wait > 0:
            self.sleep(wait)
        try:
            with self.session.get(url, headers=headers or {}, timeout=30, stream=True) as reply:
                body = b""
                for chunk in reply.iter_content(65536):
                    body += chunk
                    if len(body) > MAX_BYTES:
                        raise requests.RequestException("page too large")
                return reply.status_code, reply.headers, body
        finally:
            self.last_request[host] = self.clock()

    def allowed(self, url):
        parts = urlsplit(url)
        host = parts.hostname
        if host not in self.robots or self.clock() - self.robots[host][0] > ROBOTS_AGE:
            rules = RobotFileParser()
            try:
                status, _, body = self._get(f"{parts.scheme}://{host}/robots.txt")
            except requests.RequestException:
                return False                # RFC 9309: unreachable means keep out. Try again next round.
            if status == 200:
                rules.parse(body.decode("utf-8", "replace").splitlines())
            elif 400 <= status < 500:
                rules.allow_all = True      # RFC 9309: there is no robots.txt to obey
            else:
                return False
            self.robots[host] = (self.clock(), rules)
        return self.robots[host][1].can_fetch(AGENT, url)

    def fetch(self, url):
        state = self.store.get_state(url)
        site = self.store.get_state(site_key(url))
        if max(state["blocked_until"], site["blocked_until"]) > self.clock():
            return Response(0, note="paused")
        if not self.allowed(url):
            return Response(0, note="robots.txt says no, or could not be read")
        headers = {}
        if state["etag"]:
            headers["If-None-Match"] = state["etag"]
        if state["last_modified"]:
            headers["If-Modified-Since"] = state["last_modified"]
        try:
            status, answer, body = self._get(url, headers)
        except requests.RequestException as error:
            return Response(-1, note=type(error).__name__)
        if status not in (200, 304):
            # 429 and 5xx are about the whole site, so leave all of it alone. Anything else
            # (403, 404, a 202 bot check...) is about this page. Either way, back off instead of asking every round.
            key, old = (site_key(url), site) if status == 429 or status >= 500 else (url, state)
            failures = old["failures"] + 1
            wait = pause_seconds(answer.get("Retry-After"), failures, self.clock())
            self.store.set_state(key, old["etag"], old["last_modified"], failures, self.clock() + wait)
            return Response(status, note=f"waiting {wait / 3600:.1f} h")
        if site["failures"]:
            self.store.set_state(site_key(url), None, None, 0, 0)
        if status == 304:
            self.store.set_state(url, state["etag"], state["last_modified"], 0, 0)
            return Response(304, note="nothing new")
        return Response(200, body, "", answer.get("ETag"), answer.get("Last-Modified"))

    def accept(self, url, response):
        """Call this once the page was read successfully. Next time we ask only for changes."""
        self.store.set_state(url, response.etag, response.last_modified, 0, 0)

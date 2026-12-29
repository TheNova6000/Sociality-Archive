"""Turn a downloaded page into a list of articles. One parser per discovery method.

No internet here: text in, articles out. That makes every parser easy to test.
Each article is a dict: url, title, published (UTC ISO text or None), excerpt.
"""
import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import parse_qsl, urlencode, urljoin, urlsplit, urlunsplit

from bs4 import BeautifulSoup

EXCERPT_LENGTH = 300  # we keep a short excerpt, never the full article
ID_PARAMETERS = {"prid"}  # query values that identify a page; all others are tracking

PLACES = re.compile(
    r"\b(telangana|hyderabad|secunderabad|cyberabad|rachakonda|warangal|hanamkonda|nizamabad|"
    r"karimnagar|khammam|nalgonda|mahabubnagar|adilabad|medak|sangareddy|siddipet|rangareddy|"
    r"ranga reddy|medchal|suryapet|mancherial|jagtial|kamareddy|vikarabad|nagarkurnool|"
    r"wanaparthy|gadwal|bhadrachalam|kothagudem|ghmc|hydraa|tgsrtc)\b", re.I)


def clean_url(url):
    """Give every copy of a link the same spelling, so one article counts once."""
    parts = urlsplit(url.strip())
    host = (parts.hostname or "").removeprefix("www.")
    path = re.sub(r"/+$", "", parts.path)
    query = urlencode(sorted((k.upper(), v) for k, v in parse_qsl(parts.query) if k.lower() in ID_PARAMETERS))
    return urlunsplit(("https", host, path, query, ""))


def to_utc(text):
    """Read either date style used by feeds and sitemaps. No timezone means unknown: return None."""
    if not text or not text.strip():
        return None
    text = text.strip()
    if text.endswith(("Z", "z")):  # Python 3.9 (the Oracle server) reads "+00:00" but not "Z"
        text = text[:-1] + "+00:00"
    try:
        when = datetime.fromisoformat(text)
    except ValueError:
        try:
            when = parsedate_to_datetime(text)
        except (ValueError, TypeError):
            return None
    if when.tzinfo is None:
        return None
    return when.astimezone(timezone.utc).isoformat(timespec="seconds")


def shift(items, minutes):
    """Correct a feed whose clock is wrong by a fixed amount (see sources.json)."""
    for item in items:
        if item["published"]:
            right = datetime.fromisoformat(item["published"]) + timedelta(minutes=minutes)
            item["published"] = right.isoformat(timespec="seconds")
    return items


def plain(text):
    """Remove HTML tags and extra spaces."""
    return " ".join(BeautifulSoup(text or "", "html.parser").get_text(" ").split())


def article(url, title, published=None, excerpt=""):
    return {"url": clean_url(url), "title": plain(title), "published": to_utc(published),
            "excerpt": plain(excerpt)[:EXCERPT_LENGTH]}


def _name(element):
    return element.tag.rsplit("}", 1)[-1].lower()


def _fields(element):
    """First text value of every tag inside an element, ignoring XML namespaces."""
    found = {}
    for child in element.iter():
        if child.text and child.text.strip():
            found.setdefault(_name(child), child.text)
    return found


def parse_rss(content):
    """Method A. RSS <item> or Atom <entry>."""
    found = []
    for element in ET.fromstring(content).iter():
        if _name(element) not in ("item", "entry"):
            continue
        f = _fields(element)
        link = f.get("link")
        if not link:  # Atom keeps the address in an attribute
            links = [c for c in element if _name(c) == "link" and c.get("href")]
            links.sort(key=lambda c: c.get("rel", "alternate") != "alternate")
            link = links[0].get("href") if links else None
        if link:
            found.append(article(link, f.get("title", ""),
                                 f.get("pubdate") or f.get("published") or f.get("updated"),
                                 f.get("description") or f.get("summary", "")))
    return found


def parse_sitemap(content):
    """Method B. A sitemap that lists <url> entries."""
    root = ET.fromstring(content)
    if _name(root) != "urlset":
        raise ValueError(f"expected a sitemap of articles, got <{_name(root)}>")
    found = []
    for element in root:
        f = _fields(element)
        if f.get("loc"):
            found.append(article(f["loc"], f.get("title", ""), f.get("publication_date") or f.get("lastmod")))
    return found


def parse_section(content, page_url, article_pattern):
    """Method C. Every link on a listing page that looks like an article."""
    found = {}
    for link in BeautifulSoup(content, "html.parser").find_all("a", href=True):
        item = article(urljoin(page_url, link["href"]), link.get_text(" "))
        same_site = urlsplit(item["url"]).hostname == urlsplit(clean_url(page_url)).hostname
        if same_site and re.search(article_pattern, item["url"]):
            old = found.get(item["url"])
            if old is None or len(item["title"]) > len(old["title"]):  # picture links have no text
                found[item["url"]] = item
    return list(found.values())


def parse_gdelt(content):
    """Method D. GDELT gives the time it SAW the article, not when it was published."""
    return [article(a["url"], a.get("title", "")) for a in json.loads(content).get("articles", [])]


def is_relevant(item, source):
    """Is it about Telangana? Uses only link and title, which every method can supply."""
    words = re.sub(r"[-_/]", " ", item["url"]) + " " + item["title"]
    return bool(source["local"] or PLACES.search(words))

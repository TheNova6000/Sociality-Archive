"""Phone alert for the collector. Runs ON the server every 30 min (sociality-alert.timer).

    python3 alert.py          # check since the last run; alert if something serious is wrong
    python3 alert.py --test   # send a test message

Alerts go through ntfy (https://ntfy.sh): the server posts to a private random topic, and the
ntfy app on the phone, subscribed to that topic, shows it. The topic is in ~/sociality/alert-topic.
Only serious problems are sent (see health.problems); feed trouble stays in the laptop report.
The same alert is not repeated for 6 hours; an "all clear" is sent when things recover.
Messages hold only collector facts (no personal data).
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import health  # noqa: E402

STATE = os.path.join(health.HOME, "data", "alert-state.json")
TOPIC = os.path.join(health.HOME, "alert-topic")
REPEAT_AFTER = timedelta(hours=6)


def send(title, text, priority="high"):
    topic = open(TOPIC).read().strip()
    request = urllib.request.Request("https://ntfy.sh/" + topic, data=text.encode("utf-8"),
                                     headers={"Title": title, "Priority": priority, "Tags": "newspaper"})
    urllib.request.urlopen(request, timeout=20).read()


def kinds(messages):
    """What an alert is about, without the changing numbers, so the same trouble is not re-sent."""
    return sorted(" ".join(m.split()[:3]) for m in messages)


def main():
    now = datetime.now(timezone.utc)
    if "--test" in sys.argv:
        send("Sociality collector: test", "Alerts from the Oracle server reach this phone.", "default")
        return
    state = json.load(open(STATE)) if os.path.exists(STATE) else {
        "last": (now - timedelta(minutes=30)).isoformat(timespec="seconds"), "kinds": [], "sent_at": None}
    h = health.gather(state["last"])
    serious, _ = health.problems(h, now)
    new_kinds = kinds(serious)
    sent_at = datetime.fromisoformat(state["sent_at"]) if state["sent_at"] else None
    if serious and (new_kinds != state["kinds"] or not sent_at or now - sent_at > REPEAT_AFTER):
        send("Sociality collector: problem", "\n".join(serious) + "\n\nOn the laptop: python deploy/oracle/check.py")
        state["sent_at"] = now.isoformat(timespec="seconds")
    elif not serious and state["kinds"]:
        send("Sociality collector: all clear", "Running normally again. %d new articles since %s."
             % (h["new_articles"], state["last"][11:16] + " UTC"), "default")
        state["sent_at"] = None
    state["kinds"], state["last"] = new_kinds, now.isoformat(timespec="seconds")
    json.dump(state, open(STATE, "w"))


if __name__ == "__main__":
    main()

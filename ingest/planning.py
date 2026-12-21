from datetime import datetime, timedelta, timezone

from ingest import config
from ingest.timeutil import floor_hour, floor_slot, hours_between, slots_between

SOURCES = ("pageviews", "edits", "gdelt")


def enqueue_range(source, start, end, force=False):
    # zadania sa idempotentne, wiec ponowne kolejkowanie tego samego zakresu jest bezpieczne
    from ingest import tasks

    n = 0
    if source in ("pageviews", "all"):
        for h in hours_between(start, end):
            tasks.fetch_pageviews.delay(h.isoformat(), force)
            n += 1
    if source in ("edits", "all"):
        for h in hours_between(start, end):
            tasks.fetch_edits.delay(h.isoformat(), force)
            n += 1
    if source in ("gdelt", "all"):
        for s in slots_between(start, end):
            for feed in config.GDELT_FEEDS:
                tasks.fetch_gkg.delay(s.isoformat(), feed, force)
                n += 1
    return n


def enqueue_recent(hours=None):
    # ostatnie pelne godziny; brakujace pliki dociagaja kolejne uruchomienia
    now = datetime.now(timezone.utc)
    hours = hours or config.RECENT_HOURS
    end_h = floor_hour(now)
    end_s = floor_slot(now)
    n = enqueue_range("pageviews", end_h - timedelta(hours=hours), end_h)
    n += enqueue_range("edits", end_h - timedelta(hours=hours), end_h)
    n += enqueue_range("gdelt", end_s - timedelta(hours=hours), end_s)
    return n

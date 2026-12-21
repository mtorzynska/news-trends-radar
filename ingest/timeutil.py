from datetime import datetime, timedelta, timezone


def parse_time(value):
    # "2026-12-02", "2026-12-02T13" albo pelny ISO; zawsze UTC
    if isinstance(value, datetime):
        dt = value
    elif len(value) == 13:
        dt = datetime.strptime(value, "%Y-%m-%dT%H")
    else:
        dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def floor_hour(dt):
    return dt.replace(minute=0, second=0, microsecond=0)


def floor_slot(dt):
    return dt.replace(minute=dt.minute - dt.minute % 15, second=0, microsecond=0)


def hours_between(start, end):
    # [start, end), co godzine
    t = floor_hour(start)
    if t < start:
        t += timedelta(hours=1)
    while t < end:
        yield t
        t += timedelta(hours=1)


def slots_between(start, end):
    # [start, end), co 15 minut (rytm GDELT)
    t = floor_slot(start)
    if t < start:
        t += timedelta(minutes=15)
    while t < end:
        yield t
        t += timedelta(minutes=15)


def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")

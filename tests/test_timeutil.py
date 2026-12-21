from datetime import datetime, timezone

from ingest.timeutil import hours_between, parse_time, slots_between


def test_parse_time_formats_are_utc():
    assert parse_time("2026-12-02") == datetime(2026, 12, 2, tzinfo=timezone.utc)
    assert parse_time("2026-12-02T13") == datetime(2026, 12, 2, 13, tzinfo=timezone.utc)
    assert parse_time("2026-12-02T14:00:00+01:00") == datetime(2026, 12, 2, 13, tzinfo=timezone.utc)


def test_hours_between_is_half_open():
    hours = list(hours_between(parse_time("2026-12-02T22"), parse_time("2026-12-03T01")))
    assert [h.hour for h in hours] == [22, 23, 0]


def test_slots_between_rounds_up_start():
    start = datetime(2026, 12, 2, 12, 7, tzinfo=timezone.utc)
    end = datetime(2026, 12, 2, 13, 0, tzinfo=timezone.utc)
    assert [s.minute for s in slots_between(start, end)] == [15, 30, 45]

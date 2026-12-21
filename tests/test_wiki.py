from datetime import datetime, timezone

from ingest import wiki

HOUR = datetime(2026, 12, 2, 12, tzinfo=timezone.utc)


def test_pageviews_url_and_key():
    assert wiki.pageviews_url(HOUR) == (
        "https://dumps.wikimedia.org/other/pageviews/2026/2026-12/pageviews-20261202-120000.gz")
    assert wiki.pageviews_key(HOUR) == "pageviews/2026/12/02/pageviews-20261202-12.txt.gz"


def test_filter_pageviews_keeps_only_selected_projects():
    lines = [
        b'"" Category:Contents 1 0\n',
        b"en Main_Page 1000 0\n",
        b"pl Mundial_2026 1532 0\n",
        b"pl.d kot 3 0\n",
        b"pl.m Mundial_2026 4871 0",
        b"plx Fake 1 0\n",
    ]
    kept, total = wiki.filter_pageviews(lines, ["pl", "pl.m"])
    assert total == 6
    assert kept == [b"pl Mundial_2026 1532 0\n", b"pl.m Mundial_2026 4871 0\n"]


def test_edits_params_cover_one_hour():
    p = wiki.edits_params(HOUR)
    assert p["arvstart"] == "2026-12-02T12:00:00Z"
    assert p["arvend"] == "2026-12-02T12:59:59Z"
    assert p["arvnamespace"] == 0


def test_flatten_revisions():
    payload = {"query": {"allrevisions": [
        {"pageid": 1, "title": "Kot", "revisions": [
            {"revid": 10, "parentid": 9, "user": "~2026-1", "temp": True, "timestamp": "2026-12-02T12:00:29Z",
             "size": 100, "tags": ["mw-reverted"]},
            {"revid": 11, "parentid": 10, "user": "Ala", "minor": True, "timestamp": "2026-12-02T12:05:00Z",
             "size": 120, "tags": []},
        ]},
    ]}}
    rows = list(wiki.flatten_revisions(payload))
    assert [r["revid"] for r in rows] == [10, 11]
    assert rows[0]["temp"] is True and rows[0]["title"] == "Kot"
    assert rows[1]["minor"] is True and rows[1]["anon"] is False

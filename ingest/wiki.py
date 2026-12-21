from datetime import timedelta

from ingest.timeutil import iso

DUMPS_URL = "https://dumps.wikimedia.org/other/pageviews/{t:%Y}/{t:%Y-%m}/pageviews-{t:%Y%m%d-%H}0000.gz"
API_URL = "https://{wiki}.wikipedia.org/w/api.php"


def pageviews_url(hour):
    return DUMPS_URL.format(t=hour)


def pageviews_key(hour):
    return f"pageviews/{hour:%Y/%m/%d}/pageviews-{hour:%Y%m%d-%H}.txt.gz"


def filter_pageviews(lines, projects):
    # linia: "<projekt> <tytul> <odslony> <rozmiar>"; zostaja tylko wybrane projekty
    wanted = {p.encode() for p in projects}
    kept, total = [], 0
    for line in lines:
        total += 1
        code = line.split(b" ", 1)[0]
        if code in wanted:
            kept.append(line if line.endswith(b"\n") else line + b"\n")
    return kept, total


def edits_key(wiki, hour):
    return f"edits/{wiki}wiki/{hour:%Y/%m/%d}/edits-{hour:%Y%m%d-%H}.jsonl.gz"


def edits_params(hour):
    return {
        "action": "query",
        "list": "allrevisions",
        "arvnamespace": 0,
        "arvdir": "newer",
        "arvstart": iso(hour),
        "arvend": iso(hour + timedelta(hours=1) - timedelta(seconds=1)),
        "arvlimit": 500,
        "arvprop": "ids|timestamp|user|userid|size|flags|tags",
        "format": "json",
        "formatversion": 2,
        "maxlag": 5,
    }


def flatten_revisions(payload):
    for page in payload.get("query", {}).get("allrevisions", []):
        for rev in page.get("revisions", []):
            yield {
                "pageid": page.get("pageid"),
                "title": page.get("title"),
                "revid": rev.get("revid"),
                "parentid": rev.get("parentid"),
                "timestamp": rev.get("timestamp"),
                "user": rev.get("user"),
                "userid": rev.get("userid"),
                "anon": bool(rev.get("anon", False)),
                "temp": bool(rev.get("temp", False)),
                "minor": bool(rev.get("minor", False)),
                "size": rev.get("size"),
                "tags": rev.get("tags", []),
            }

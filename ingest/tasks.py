import gzip
import json
import zipfile
from datetime import datetime, timedelta, timezone

import requests
import urllib3
from celery.utils.log import get_task_logger

from ingest import config, gdelt, storage, wiki
from ingest.celery_app import app
from ingest.timeutil import parse_time

logger = get_task_logger(__name__)

RETRY = dict(
    bind=True,
    autoretry_for=(requests.RequestException, urllib3.exceptions.HTTPError, OSError, EOFError, zipfile.BadZipFile),
    retry_backoff=30,
    retry_backoff_max=600,
    retry_jitter=True,
    max_retries=5,
)

_session = None


def session():
    global _session
    if _session is None:
        _session = requests.Session()
        _session.headers["User-Agent"] = config.USER_AGENT
    return _session


def jsonl_gz(rows):
    return gzip.compress("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8"))


def mb(n):
    return n / 1e6


@app.task(**RETRY)
def fetch_pageviews(self, hour, force=False):
    hour = parse_time(hour)
    key = wiki.pageviews_key(hour)
    if not force and storage.exists(key):
        return {"key": key, "status": "exists"}

    url = wiki.pageviews_url(hour)
    with session().get(url, stream=True, timeout=config.HTTP_TIMEOUT) as resp:
        if resp.status_code == 404:
            logger.info("Not published yet: %s", url)
            return {"key": key, "status": "missing"}
        resp.raise_for_status()
        bytes_in = int(resp.headers.get("Content-Length", 0))
        # strumieniowo: caly plik nie trafia na dysk ani do pamieci
        with gzip.GzipFile(fileobj=resp.raw) as gz:
            kept, total = wiki.filter_pageviews(gz, config.PAGEVIEW_PROJECTS)

    data = gzip.compress(b"".join(kept))
    storage.put_bytes(key, data, {"bytes-in": bytes_in, "lines-in": total, "lines-out": len(kept)})
    logger.info("Pageviews %s: kept %d/%d lines, %.1f MB -> %.2f MB",
                key, len(kept), total, mb(bytes_in), mb(len(data)))
    return {"key": key, "status": "saved", "lines": len(kept)}


@app.task(**RETRY)
def fetch_edits(self, hour, force=False):
    hour = parse_time(hour)
    key = wiki.edits_key(config.WIKI, hour)
    if hour + timedelta(hours=1) > datetime.now(timezone.utc):
        return {"key": key, "status": "not-finished"}
    if not force and storage.exists(key):
        return {"key": key, "status": "exists"}

    url = wiki.API_URL.format(wiki=config.WIKI)
    params = wiki.edits_params(hour)
    rows, bytes_in, calls = [], 0, 0
    while True:
        resp = session().get(url, params=params, timeout=config.HTTP_TIMEOUT)
        resp.raise_for_status()
        bytes_in += len(resp.content)
        calls += 1
        payload = resp.json()
        if "error" in payload:
            # maxlag = serwery Wikipedii przeciazone, trzeba poczekac
            if payload["error"].get("code") == "maxlag":
                raise self.retry(countdown=60)
            raise RuntimeError(f"API error: {payload['error']}")
        rows.extend(wiki.flatten_revisions(payload))
        if "continue" not in payload:
            break
        params = {**params, **payload["continue"]}

    data = jsonl_gz(rows)
    storage.put_bytes(key, data, {"bytes-in": bytes_in, "lines-in": len(rows), "lines-out": len(rows), "calls": calls})
    logger.info("Edits %s: %d revisions in %d calls", key, len(rows), calls)
    return {"key": key, "status": "saved", "lines": len(rows)}


@app.task(**RETRY)
def fetch_gkg(self, slot, feed, force=False):
    slot = parse_time(slot)
    key = gdelt.gkg_key(slot, feed)
    if not force and storage.exists(key):
        return {"key": key, "status": "exists"}

    url = gdelt.gkg_url(slot, feed)
    resp = session().get(url, timeout=config.HTTP_TIMEOUT)
    if resp.status_code == 404:
        logger.info("Not published yet: %s", url)
        return {"key": key, "status": "missing"}
    resp.raise_for_status()

    text = gdelt.unzip_single(resp.content)
    langs = None if feed == "english" or "all" in config.GDELT_LANGS else set(config.GDELT_LANGS)
    rows, total = gdelt.parse_gkg(text, langs)

    data = jsonl_gz(rows)
    storage.put_bytes(key, data, {"bytes-in": len(resp.content), "lines-in": total, "lines-out": len(rows)})
    logger.info("GDELT %s: kept %d/%d articles, %.1f MB -> %.2f MB",
                key, len(rows), total, mb(len(resp.content)), mb(len(data)))
    return {"key": key, "status": "saved", "lines": len(rows)}


@app.task
def enqueue_recent():
    from ingest import planning
    return planning.enqueue_recent()

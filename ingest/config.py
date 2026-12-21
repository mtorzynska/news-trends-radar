import os


def _list(name, default):
    return [x.strip() for x in os.getenv(name, default).split(",") if x.strip()]


BROKER_URL = os.getenv("BROKER_URL", "redis://redis:6379/0")
RESULT_BACKEND = os.getenv("RESULT_BACKEND", "redis://redis:6379/1")

S3_ENDPOINT = os.getenv("S3_ENDPOINT", "storage:9000")
S3_ACCESS_KEY = os.getenv("S3_ACCESS_KEY", "rustfsadmin")
S3_SECRET_KEY = os.getenv("S3_SECRET_KEY", "rustfsadmin")
S3_BUCKET = os.getenv("S3_BUCKET", "raw")
S3_SECURE = os.getenv("S3_SECURE", "false").lower() == "true"

# kod jezyka Wikipedii; pageviews: desktop + mobile
WIKI = os.getenv("WIKI", "pl")
PAGEVIEW_PROJECTS = _list("PAGEVIEW_PROJECTS", f"{WIKI},{WIKI}.m")

# translation = media nieanglojezyczne, filtrowane po jezyku zrodla
GDELT_FEEDS = _list("GDELT_FEEDS", "english,translation")
GDELT_LANGS = _list("GDELT_LANGS", "pol")

# Wikimedia wymaga User-Agenta z kontaktem
CONTACT = os.getenv("CONTACT", "")
USER_AGENT = f"news-trends-radar/0.1 (student project, PWr; {CONTACT or 'contact not set'})"
HTTP_TIMEOUT = int(os.getenv("HTTP_TIMEOUT", "120"))

RECENT_HOURS = int(os.getenv("RECENT_HOURS", "6"))

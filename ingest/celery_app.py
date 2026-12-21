from celery import Celery
from celery.schedules import crontab

from ingest import config

app = Celery("ingest", broker=config.BROKER_URL, backend=config.RESULT_BACKEND, include=["ingest.tasks"])

# osobna kolejka na kazde zrodlo, zeby limity jednego nie blokowaly reszty
app.conf.update(
    task_routes={
        "ingest.tasks.fetch_pageviews": {"queue": "dumps"},
        "ingest.tasks.fetch_edits": {"queue": "wikiapi"},
        "ingest.tasks.fetch_gkg": {"queue": "gdelt"},
        "ingest.tasks.enqueue_recent": {"queue": "default"},
    },
    task_default_queue="default",
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    result_expires=3600,
    worker_send_task_events=True,
    task_send_sent_event=True,
    timezone="UTC",
    beat_schedule={
        "enqueue-recent": {"task": "ingest.tasks.enqueue_recent", "schedule": crontab(minute="*/15")},
    },
)

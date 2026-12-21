# to samo co celery beat; pozniej jako CronJob w Kubernetesie
import sys

from ingest.planning import enqueue_recent

if __name__ == "__main__":
    hours = int(sys.argv[1]) if len(sys.argv) > 1 else None
    print(f"Enqueued {enqueue_recent(hours)} tasks")

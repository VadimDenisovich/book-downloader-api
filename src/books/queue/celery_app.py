from celery import Celery

from books.config import get_settings

celery_app = Celery("books", broker=get_settings().broker_url)
celery_app.conf.update(
    task_track_started=True,
    result_backend=f"db+{get_settings().db_url}",
    task_acks_late=True,           # конвертация долгая — ack после выполнения
    worker_prefetch_multiplier=1,
)
celery_app.autodiscover_tasks(["books.queue"])

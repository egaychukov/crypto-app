from celery import Celery
from celery.schedules import crontab

from .core.config import settings


app = Celery(
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_BACKEND_URL,
    include=[
        "app.tasks.extract",
        "app.tasks.transform",
        "app.tasks.load",
        "app.tasks.pipeline",
    ]
)

app.conf.timezone = "UTC"

app.conf.beat_schedule = {
    "run-etl-pipeline": {
        "task": "app.tasks.pipeline.run_etl_pipeline",
        "schedule": crontab(minute="*/10"),
    },
}

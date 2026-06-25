from celery import Celery
from app.config import settings

celery_app = Celery(
    "adaaltpk",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=["app.tasks.scrape_news", "app.tasks.rti_followup"],
)

celery_app.conf.beat_schedule = {
    "scrape-every-30-minutes": {
        "task": "app.tasks.scrape_news.scheduled_scrape",
        "schedule": 1800.0,
    },
    "google-news-every-5-minutes": {
        "task": "app.tasks.scrape_news.google_news_scrape",
        "schedule": 300.0,
    },
    "check-rti-due-dates-daily": {
        "task": "app.tasks.rti_followup.check_due_rtis",
        "schedule": 86400.0,
    },
}

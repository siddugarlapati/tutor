from celery import Celery
from celery.schedules import crontab
from app.config import get_settings

settings = get_settings()

# Create Celery app
celery_app = Celery(
    'ai_tutor_workers',
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=['workers.crawler', 'workers.indexer', 'workers.analytics']
)

# Celery configuration
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1 hour max
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=100,
)

# Scheduled tasks
celery_app.conf.beat_schedule = {
    'crawl-web-daily': {
        'task': 'workers.crawler.crawl_web_sources',
        'schedule': crontab(hour=2, minute=0),  # 2 AM daily
    },
    'update-freshness-scores': {
        'task': 'workers.indexer.update_freshness_scores',
        'schedule': crontab(hour=3, minute=0),  # 3 AM daily
    },
    'aggregate-analytics': {
        'task': 'workers.analytics.aggregate_daily_analytics',
        'schedule': crontab(hour=1, minute=0),  # 1 AM daily
    },
}

if __name__ == '__main__':
    celery_app.start()

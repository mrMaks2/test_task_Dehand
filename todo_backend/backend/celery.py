import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')

app = Celery('backend')

app.config_from_object('django.conf:settings', namespace='CELERY')

app.autodiscover_tasks()

app.conf.beat_schedule = {
    'check-overdue-tasks-every-5-minutes': {
        'task': 'tasks.tasks.check_overdue_tasks',
        'schedule': crontab(minute='*/5'),  # Каждые 5 минут
    },
    'cleanup-old-tasks-daily': {
        'task': 'tasks.tasks.cleanup_old_tasks',
        'schedule': crontab(hour=3, minute=0),  # Ежедневно в 3:00
    },
}

@app.task(bind=True, ignore_result=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
from celery import shared_task
from django.utils import timezone
from django.contrib.auth.models import User
from .models import Task
import logging

logger = logging.getLogger(__name__)

@shared_task
def check_overdue_tasks():
    """Проверка просроченных задач"""
    now = timezone.now()
    overdue_tasks = Task.objects.filter(
        due_date__lt=now,
        status__in=['pending', 'in_progress']
    ).select_related('user')
    
    for task in overdue_tasks:
        logger.info(f"Задача просрочена: {task.title} (Пользователь: {task.user.username})")
        # Здесь можно добавить отправку уведомлений
        # Например: send_notification.delay(task.user.id, f"Задача '{task.title}' просрочена!")
    
    return f"Найдено {overdue_tasks.count()} просроченных задач"

@shared_task
def cleanup_old_tasks(days=30):
    """Очистка старых выполненных задач"""
    cutoff_date = timezone.now() - timezone.timedelta(days=days)
    old_tasks = Task.objects.filter(
        status='completed',
        completed_at__lt=cutoff_date
    )
    
    count = old_tasks.count()
    old_tasks.delete()
    
    logger.info(f"Удалено {count} старых выполненных задач")
    return f"Удалено {count} задач"
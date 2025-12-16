from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Task, Category
import logging

logger = logging.getLogger(__name__)

@receiver(post_save, sender=Task)
def task_saved(sender, instance, created, **kwargs):
    if created:
        logger.info(f"Новая задача создана: {instance.title} (ID: {instance.id})")
    else:
        logger.info(f"Задача обновлена: {instance.title} (ID: {instance.id})")

@receiver(post_delete, sender=Task)
def task_deleted(sender, instance, **kwargs):
    logger.info(f"Задача удалена: {instance.title} (ID: {instance.id})")
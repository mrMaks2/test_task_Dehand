from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from tasks.models import Category, Task
from django.utils import timezone
import random
from datetime import timedelta

class Command(BaseCommand):
    help = 'Creates sample data for testing'
    
    def handle(self, *args, **options):
        # Создаем тестового пользователя
        user, created = User.objects.get_or_create(
            username='telegram_user',
            defaults={
                'email': 'telegram@example.com',
                'is_staff': False,
                'is_superuser': False
            }
        )
        if created:
            user.set_password('telegram123')
            user.save()
            self.stdout.write(self.style.SUCCESS(f'Создан тестовый пользователь (ID: {user.id})'))
        
        # Также создаем пользователя для администратора
        admin_user, _ = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@example.com',
                'is_staff': True,
                'is_superuser': True
            }
        )
        if admin_user.password == 'admin':  # Проверяем, не установлен ли уже пароль
            admin_user.set_password('admin')
            admin_user.save()
        
        # Создаем категории
        categories_data = [
            {'name': 'Работа', 'color': '#FF6B6B'},
            {'name': 'Личное', 'color': '#4ECDC4'},
            {'name': 'Учеба', 'color': '#45B7D1'},
            {'name': 'Здоровье', 'color': '#96CEB4'},
            {'name': 'Финансы', 'color': '#FFEAA7'},
        ]
        
        categories = []
        for cat_data in categories_data:
            cat, created = Category.objects.get_or_create(**cat_data)
            categories.append(cat)
            if created:
                self.stdout.write(f"Создана категория: {cat.name}")
        
        # Создаем задачи для тестового пользователя
        tasks_data = [
            {
                'title': 'Тестовая задача 1',
                'description': 'Описание первой тестовой задачи',
                'priority': 'high',
                'status': 'pending',
            },
            {
                'title': 'Тестовая задача 2',
                'description': 'Описание второй тестовой задачи',
                'priority': 'medium',
                'status': 'in_progress',
            },
        ]
        
        for i, task_data in enumerate(tasks_data):
            due_date = timezone.now() + timedelta(days=random.randint(1, 30))
            task, created = Task.objects.get_or_create(
                user=user,
                title=task_data['title'],
                defaults={
                    'description': task_data['description'],
                    'category': random.choice(categories) if categories else None,
                    'priority': task_data['priority'],
                    'status': task_data['status'],
                    'due_date': due_date,
                }
            )
            if created:
                self.stdout.write(f"Создана задача: {task.title}")
        
        self.stdout.write(self.style.SUCCESS('Тестовые данные созданы успешно!'))
        self.stdout.write(f'Пользователь для телеграм бота: telegram_user (ID: {user.id})')
        self.stdout.write('Администратор: admin / admin')
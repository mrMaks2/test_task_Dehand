from rest_framework import permissions

class IsBotOrReadOnly(permissions.BasePermission):
    """
    Разрешение для телеграм бота или только чтение.
    Бот идентифицируется по специальному заголовку.
    """
    def has_permission(self, request, view):
        # Разрешаем GET, HEAD, OPTIONS запросы всем
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Для POST запросов проверяем заголовок
        bot_token = request.META.get('HTTP_X_TELEGRAM_BOT_TOKEN')
        if bot_token:
            # Проверяем токен (в реальном приложении нужно хранить в настройках)
            from django.conf import settings
            expected_token = getattr(settings, 'TELEGRAM_BOT_TOKEN', None)
            return bot_token == expected_token
        
        return False

class AllowBotCreate(permissions.BasePermission):
    """
    Разрешение для создания задач ботом.
    """
    def has_permission(self, request, view):
        # Разрешаем только POST запросы от бота
        if request.method == 'POST':
            # Проверяем заголовок бота
            bot_token = request.META.get('HTTP_X_TELEGRAM_BOT_TOKEN')
            if bot_token:
                from django.conf import settings
                expected_token = getattr(settings, 'TELEGRAM_BOT_TOKEN', None)
                return bot_token == expected_token
        return False
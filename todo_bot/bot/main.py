import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram_dialog import setup_dialogs
from decouple import config

from .handlers import router
from .dialogs import task_dialog, tasks_list_dialog
from .config import config as app_config

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def test_api_connection():
    """Тестирование соединения с API"""
    import aiohttp
    
    url = app_config.DJANGO_API_URL.replace('/api', '')
    logger.info(f"Testing connection to {url}")
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=10) as response:
                text = await response.text()
                logger.info(f"✓ Successfully connected to API. Status: {response.status}")
                logger.info(f"Response: {text[:100]}...")
                return True
    except Exception as e:
        logger.error(f"✗ Failed to connect to API: {e}")
        return False

async def main():
    # Получение токена из переменных окружения
    TELEGRAM_BOT_TOKEN = app_config.TELEGRAM_BOT_TOKEN
    if not TELEGRAM_BOT_TOKEN or TELEGRAM_BOT_TOKEN == 'your_bot_token_here':
        logger.error("Токен бота не указан. Укажите TELEGRAM_BOT_TOKEN в .env файле")
        logger.info("Пример .env файла:")
        logger.info("TELEGRAM_BOT_TOKEN=ваш_реальный_токен_здесь")
        return
    
    logger.info(f"Using API URL: {app_config.DJANGO_API_URL}")
    
    # Тестирование соединения
    success = await test_api_connection()
    if not success:
        logger.error("Cannot connect to Django API. Check if backend is running.")
        logger.info("Try running: docker-compose logs backend")
        return
    
    # Инициализация бота и диспетчера
    bot = Bot(token=TELEGRAM_BOT_TOKEN)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)
    
    # Регистрация роутеров и диалогов
    dp.include_router(router)
    dp.include_router(task_dialog)
    dp.include_router(tasks_list_dialog)
    setup_dialogs(dp)
    
    # Запуск бота
    logger.info("Bot started successfully")
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())
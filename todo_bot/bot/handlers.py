from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from datetime import datetime
import logging

from .dialogs import StartSG, TaskSG
from .api_client import DjangoAPIClient
from .config import config

router = Router()
logger = logging.getLogger(__name__)

@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    """Обработчик команды /start"""
    await message.answer(
        "👋 Добро пожаловать в ToDo Manager!\n\n"
        "Я помогу вам управлять вашими задачами.\n\n"
        "Доступные команды:\n"
        "/tasks - Показать мои задачи\n"
        "/new - Создать новую задачу\n"
        "/help - Помощь"
    )
    
    # Сохраняем user_id в состоянии
    await state.update_data(user_id=message.from_user.id)

@router.message(Command("tasks"))
async def cmd_tasks(message: Message, state: FSMContext):
    """Обработчик команды /tasks - показать список задач"""
    await message.answer(
        "📋 Загружаю ваши задачи...\n"
        "Используйте кнопки ниже для навигации."
    )
    
    async with DjangoAPIClient(config.DJANGO_API_URL) as api:
        tasks = await api.get_tasks(message.from_user.id)
        
        if tasks and not isinstance(tasks, dict) and 'error' not in tasks:
            response = "📋 Ваши задачи:\n\n"
            for i, task in enumerate(tasks[:10], 1):  # Ограничиваем 10 задач
                status_emoji = {
                    'pending': '⏳',
                    'in_progress': '🔄',
                    'completed': '✅',
                    'cancelled': '❌'
                }.get(task.get('status', 'pending'), '📝')
                
                priority_emoji = {
                    'low': '🔵',
                    'medium': '🟡',
                    'high': '🟠',
                    'urgent': '🔴'
                }.get(task.get('priority', 'medium'), '⚪')
                
                created_at = task.get('created_at', 'N/A')
                if created_at != 'N/A':
                    # Упрощаем формат даты для отображения
                    created_at = created_at.replace('T', ' ')[:16]
                
                response += (
                    f"{i}. {status_emoji} {priority_emoji} {task.get('title', 'Без названия')}\n"
                    f"   📅 Создана: {created_at}\n"
                    f"   📌 Статус: {task.get('status_display', task.get('status', 'N/A'))}\n"
                )
                
                if task.get('category'):
                    category = task.get('category', {})
                    response += f"   🏷️ Категория: {category.get('name', 'N/A')}\n"
                
                if task.get('due_date'):
                    due_date = task.get('due_date')
                    if due_date != 'N/A':
                        due_date = due_date.replace('T', ' ')[:16]
                    response += f"   ⏰ Дедлайн: {due_date}\n"
                
                response += "\n"
            
            await message.answer(response)
        else:
            if isinstance(tasks, dict) and 'error' in tasks:
                await message.answer(f"❌ Ошибка при загрузке задач: {tasks['error']}")
            else:
                await message.answer("📭 У вас пока нет задач. Создайте первую с помощью /new")

@router.message(Command("new"))
async def cmd_new_task(message: Message, state: FSMContext):
    """Обработчик команды /new - создать новую задачу"""
    await message.answer(
        "📝 Давайте создадим новую задачу!\n"
        "Введите название задачи:"
    )
    await state.set_state(StartSG.waiting_for_title)

@router.message(Command("help"))
async def cmd_help(message: Message):
    """Обработчик команды /help"""
    help_text = (
        "🆘 Помощь по использованию бота:\n\n"
        "📋 <b>Основные команды:</b>\n"
        "/start - Начать работу с ботом\n"
        "/tasks - Показать список задач\n"
        "/new - Создать новую задачу\n"
        "/help - Показать это сообщение\n\n"
        "🎯 <b>Возможности:</b>\n"
        "• Создание задач с названием и описанием\n"
        "• Указание категорий (тегов)\n"
        "• Назначение приоритетов\n"
        "• Установка даты выполнения\n"
        "• Просмотр всех ваших задач\n\n"
        "⏰ <b>Уведомления:</b>\n"
        "Бот будет уведомлять вас о наступлении дедлайнов!"
    )
    await message.answer(help_text, parse_mode="HTML")

async def parse_date(date_str: str) -> datetime:
    """Парсинг даты в разных форматах"""
    date_formats = [
        '%Y-%m-%d %H:%M',  # 2024-12-31 18:00
        '%Y-%m-%d %H:%M:%S',  # 2024-12-31 18:00:00
        '%d.%m.%Y %H:%M',  # 31.12.2024 18:00
        '%d/%m/%Y %H:%M',  # 31/12/2024 18:00
        '%Y-%m-%d',  # 2024-12-31
        '%d.%m.%Y',  # 31.12.2024
    ]
    
    for fmt in date_formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    
    raise ValueError(f"Неверный формат даты: {date_str}")

@router.message(F.text)
async def handle_text(message: Message, state: FSMContext):
    """Обработка текстовых сообщений"""
    current_state = await state.get_state()
    text = message.text.strip()
    
    if current_state == StartSG.waiting_for_title:
        # Сохраняем заголовок и запрашиваем описание
        await state.update_data(title=text)
        await message.answer("📝 Теперь введите описание задачи (или нажмите /skip):")
        await state.set_state(StartSG.waiting_for_description)
    
    elif current_state == StartSG.waiting_for_description:
        # Сохраняем описание
        await state.update_data(description=text)
        
        # Получаем список категорий
        async with DjangoAPIClient(config.DJANGO_API_URL) as api:
            categories = await api.get_categories()
            
            if categories and not isinstance(categories, dict) and 'error' not in categories:
                # Показываем список категорий
                keyboard_text = "🏷️ Выберите категорию (введите номер) или введите новое название:\n\n"
                for i, cat in enumerate(categories[:10], 1):
                    keyboard_text += f"{i}. {cat.get('name', 'N/A')}\n"
                
                keyboard_text += "\nИли введите /skip чтобы пропустить"
                await message.answer(keyboard_text)
                await state.update_data(available_categories=categories)
            else:
                await message.answer("🏷️ Введите название категории (или /skip):")
            
            await state.set_state(StartSG.waiting_for_category)
    
    elif current_state == StartSG.waiting_for_category:
        # Обработка выбора категории
        data = await state.get_data()
        available_categories = data.get('available_categories', [])
        
        if available_categories:
            # Проверяем, является ли ввод номером категории
            if text.isdigit():
                index = int(text) - 1
                if 0 <= index < len(available_categories):
                    category = available_categories[index]
                    await state.update_data(category_id=category.get('id'))
                    await message.answer(f"✅ Выбрана категория: {category.get('name')}")
                else:
                    await message.answer("❌ Неверный номер категории. Попробуйте снова или введите /skip")
                    return
            elif text.lower() == '/skip':
                await cmd_skip(message, state)
                return
            else:
                # Создаем новую категорию
                await state.update_data(new_category_name=text)
                await message.answer(f"✅ Новая категория: {text}")
        else:
            if text.lower() == '/skip':
                await cmd_skip(message, state)
                return
            # Просто сохраняем название категории
            await state.update_data(new_category_name=text)
        
        # Запрашиваем приоритет
        priority_text = (
            "🎯 Выберите приоритет задачи:\n\n"
            "1. 🔵 Низкий\n"
            "2. 🟡 Средний\n"
            "3. 🟠 Высокий\n"
            "4. 🔴 Срочный\n\n"
            "Введите номер приоритета (1-4):"
        )
        await message.answer(priority_text)
        await state.set_state(StartSG.waiting_for_priority)
    
    elif current_state == StartSG.waiting_for_priority:
        # Обработка выбора приоритета
        priority_map = {
            '1': 'low',
            '2': 'medium',
            '3': 'high',
            '4': 'urgent'
        }
        
        if text in priority_map:
            priority = priority_map[text]
            priority_display = {
                'low': '🔵 Низкий',
                'medium': '🟡 Средний',
                'high': '🟠 Высокий',
                'urgent': '🔴 Срочный'
            }[priority]
            
            await state.update_data(priority=priority)
            await message.answer(f"✅ Выбран приоритет: {priority_display}")
            
            # Запрашиваем дату выполнения
            await message.answer(
                "📅 Введите дату выполнения (в формате ГГГГ-ММ-ДД ЧЧ:ММ)\n"
                "Например: 2024-12-31 18:00\n\n"
                "Или введите /skip чтобы не устанавливать дедлайн"
            )
            await state.set_state(StartSG.waiting_for_due_date)
        else:
            await message.answer("❌ Неверный номер приоритета. Введите число от 1 до 4")
    
    elif current_state == StartSG.waiting_for_due_date:
        # Обработка ввода даты
        if text.lower() == '/skip':
            await state.update_data(due_date=None)
            await message.answer("✅ Дедлайн не установлен")
            
            # Создаем задачу
            await create_task_from_state(message, state)
        else:
            try:
                # Парсим дату
                due_date = await parse_date(text)
                await state.update_data(due_date=due_date.isoformat())
                await message.answer(f"✅ Дедлайн установлен: {due_date.strftime('%Y-%m-%d %H:%M')}")
                
                # Создаем задачу
                await create_task_from_state(message, state)
            except ValueError as e:
                await message.answer(
                    f"❌ Неверный формат даты: {e}\n"
                    "Пожалуйста, введите дату в формате ГГГГ-ММ-ДД ЧЧ:ММ\n"
                    "Например: 2024-12-31 18:00\n"
                    "Или введите /skip чтобы пропустить"
                )

@router.message(Command("skip"))
async def cmd_skip(message: Message, state: FSMContext):
    """Обработчик команды /skip для пропуска шагов"""
    current_state = await state.get_state()
    
    if current_state == StartSG.waiting_for_description:
        await state.update_data(description="")
        await message.answer("✅ Описание пропущено")
        
        # Переходим к выбору категории
        async with DjangoAPIClient(config.DJANGO_API_URL) as api:
            categories = await api.get_categories()
            
            if categories and not isinstance(categories, dict) and 'error' not in categories:
                keyboard_text = "🏷️ Выберите категорию (введите номер) или введите новое название:\n\n"
                for i, cat in enumerate(categories[:10], 1):
                    keyboard_text += f"{i}. {cat.get('name', 'N/A')}\n"
                
                keyboard_text += "\nИли введите /skip чтобы пропустить"
                await message.answer(keyboard_text)
                await state.update_data(available_categories=categories)
            else:
                await message.answer("🏷️ Введите название категории (или /skip):")
            
            await state.set_state(StartSG.waiting_for_category)
    
    elif current_state == StartSG.waiting_for_category:
        await state.update_data(category_id=None, new_category_name=None)
        await message.answer("✅ Категория не указана")
        
        # Переходим к выбору приоритета
        priority_text = (
            "🎯 Выберите приоритет задачи:\n\n"
            "1. 🔵 Низкий\n"
            "2. 🟡 Средний\n"
            "3. 🟠 Высокий\n"
            "4. 🔴 Срочный\n\n"
            "Введите номер приоритета (1-4):"
        )
        await message.answer(priority_text)
        await state.set_state(StartSG.waiting_for_priority)
    
    elif current_state == StartSG.waiting_for_priority:
        # Устанавливаем приоритет по умолчанию
        await state.update_data(priority='medium')
        await message.answer("✅ Установлен приоритет по умолчанию: 🟡 Средний")
        
        # Запрашиваем дату выполнения
        await message.answer(
            "📅 Введите дату выполнения (в формате ГГГГ-ММ-ДД ЧЧ:ММ)\n"
            "Например: 2024-12-31 18:00\n\n"
            "Или введите /skip чтобы не устанавливать дедлайн"
        )
        await state.set_state(StartSG.waiting_for_due_date)
    
    elif current_state == StartSG.waiting_for_due_date:
        await state.update_data(due_date=None)
        await message.answer("✅ Дедлайн не установлен")
        
        # Создаем задачу
        await create_task_from_state(message, state)

async def create_task_from_state(message: Message, state: FSMContext):
    """Создание задачи из данных состояния"""
    data = await state.get_data()
    
    # Подготавливаем данные для API
    task_data = {
        'title': data.get('title', 'Без названия'),
        'description': data.get('description', ''),
        'priority': data.get('priority', 'medium'),
    }
    
    # Обработка категории
    if 'category_id' in data and data['category_id']:
        task_data['category_id'] = data['category_id']
    elif 'new_category_name' in data and data['new_category_name']:
        # Создаем новую категорию
        async with DjangoAPIClient(config.DJANGO_API_URL) as api:
            # В реальном приложении нужно сначала создать категорию
            # Для простоты оставляем без категории
            await message.answer(f"ℹ️ Категория '{data['new_category_name']}' будет добавлена в будущих обновлениях")
    
    # Обработка даты выполнения
    if 'due_date' in data and data['due_date']:
        task_data['due_date'] = data['due_date']
    
    # Показываем сводку
    summary = (
        "📋 <b>Создаю задачу:</b>\n\n"
        f"📝 <b>Название:</b> {task_data['title']}\n"
        f"📄 <b>Описание:</b> {task_data['description'][:50]}{'...' if len(task_data['description']) > 50 else ''}\n"
        f"🎯 <b>Приоритет:</b> {task_data['priority']}\n"
    )
    
    if 'due_date' in task_data:
        summary += f"📅 <b>Дедлайн:</b> {task_data['due_date'][:16]}\n"
    
    await message.answer(summary, parse_mode="HTML")
    
    # Отправляем в API
    async with DjangoAPIClient(config.DJANGO_API_URL) as api:
        result = await api.create_task(task_data)
        
        if 'error' in result:
            await message.answer(f"❌ Ошибка при создании задачи: {result['error']}")
        else:
            await message.answer(
                f"✅ <b>Задача успешно создана!</b>\n\n"
                f"📝 <b>Название:</b> {result.get('title', 'N/A')}\n"
                f"📋 <b>Статус:</b> {result.get('status_display', result.get('status', 'N/A'))}\n"
                f"🎯 <b>Приоритет:</b> {result.get('priority_display', result.get('priority', 'N/A'))}\n"
                f"📅 <b>Создана:</b> {result.get('created_at', 'N/A')[:19].replace('T', ' ')}\n\n"
                f"💡 <i>Используйте /tasks чтобы посмотреть все задачи</i>",
                parse_mode="HTML"
            )
    
    # Очищаем состояние
    await state.clear()

# Дополнительные команды для отладки
@router.message(Command("state"))
async def cmd_state(message: Message, state: FSMContext):
    """Показать текущее состояние (для отладки)"""
    current_state = await state.get_state()
    data = await state.get_data()
    
    state_info = f"📊 <b>Текущее состояние:</b>\n"
    state_info += f"Состояние: {current_state}\n"
    state_info += f"Данные: {data}\n\n"
    
    await message.answer(state_info, parse_mode="HTML")

@router.message(Command("clear"))
async def cmd_clear(message: Message, state: FSMContext):
    """Очистить состояние (для отладки)"""
    await state.clear()
    await message.answer("✅ Состояние очищено")
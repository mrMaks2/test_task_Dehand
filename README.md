# ToDo Manager - Django Backend + Telegram Bot

Полнофункциональная система управления задачами с телеграм-ботом и Django бэкендом.

## Содержание

* [Особенности](#-особенности)
* [Архитектура](#️-архитектура)
* [Технологический стек](#-технологический-стек)
* [Быстрый старт](#-быстрый-старт)
* [API документация](#-api-документация)
* [Команды бота](#-команды-бота)
* [Разработка](#-разработка)
* [Деплой](#-деплой)
* [Трудности и решения](#️-трудности-и-решения)
* [Лицензия](#-лицензия)

## Особенности

* **Полный CRUD для задач и категорий** (REST API + аутентификация)
* **Telegram-бот на Aiogram 3.x** с диалогами (aiogram-dialog)
* **Кастомные Primary Keys** (без UUID, random и auto-increment)
* **Часовой пояс America/Adak (UTC-9 / UTC-10)**
* **Уведомления через Celery** о дедлайнах
* **Docker Compose** для полного окружения
* **Админка Django** для управления данными

## Архитектура

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│ Telegram User   │────▶│ Telegram Bot    │────▶│ Django API      │
│                 │     │ (Aiogram 3.x)   │     │ (DRF + Auth)   │
└─────────────────┘     └─────────────────┘     └─────────┬───────┘
                                                             │
┌─────────────────┐     ┌─────────────────┐     ┌─────────▼───────┐
│ Celery Worker   │◀────│ Redis Broker    │◀────│ PostgreSQL      │
│ (Notifications) │     │ (Queue)         │     │ (Custom IDs)   │
└─────────────────┘     └─────────────────┘     └─────────┬───────┘
                                                             │
                                                     ┌───────▼───────┐
                                                     │ Django Admin  │
                                                     └───────────────┘
```

## Технологический стек

* **Backend**: Django 4.2, Django REST Framework
* **Database**: PostgreSQL 15 (кастомные PK)
* **Bot**: Aiogram 3.3, aiogram-dialog 2.0
* **Async Tasks**: Celery 5.3 + Redis
* **Containerization**: Docker, Docker Compose
* **Timezone**: America/Adak

## Быстрый старт

### Предварительные требования

* Docker 20.10+
* Docker Compose 2.0+
* Telegram Bot Token ([@BotFather](https://t.me/botfather))

### 1. Клонирование проекта

```bash
git clone https://github.com/mrMaks2/test_task_Dehand.git
cd test_task_Dehand
```

### 2. Настройка переменных окружения

```bash
cp .env.example .env - Linux/MacOS
copy .env.example .env - Windows
```

```env
TELEGRAM_BOT_TOKEN=your_real_bot_token

SECRET_KEY=super_secret_key_min_50_chars
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1,backend

POSTGRES_DB=todo_db
POSTGRES_USER=todo_user
POSTGRES_PASSWORD=strong_password

REDIS_URL=redis://redis:6379/0
```

### 3. Запуск проекта

```bash
docker-compose up --build -d
```

```bash
docker-compose ps
docker-compose logs -f
```

### 4. Инициализация базы данных

```bash
docker-compose exec backend python manage.py createsuperuser
docker-compose exec backend python manage.py create_sample_data
```

### 5. Доступные сервисы

| Сервис       | URL                                                        |
| ------------ | ---------------------------------------------------------- |
| Django API   | [http://localhost:8000](http://localhost:8000)             |
| Django Admin | [http://localhost:8000/admin](http://localhost:8000/admin) |
| Swagger API  | [http://localhost:8000/api](http://localhost:8000/api)     |
| Telegram Bot | @your_bot_name                                             |

## API документация

### Tasks

```http
GET    /api/tasks/
POST   /api/tasks/
GET    /api/tasks/{id}/
PUT    /api/tasks/{id}/
DELETE /api/tasks/{id}/
POST   /api/tasks/{id}/complete/
GET    /api/tasks/overdue/
```

Фильтрация:

```
/api/tasks/?status=pending
/api/tasks/?priority=high
/api/tasks/?category_id=CAT123
/api/tasks/?sort_by=due_date
```

### Categories

```http
GET    /api/categories/
POST   /api/categories/
GET    /api/categories/{id}/
PUT    /api/categories/{id}/
DELETE /api/categories/{id}/
```

## Команды бота

| Команда | Описание        |
| ------- | --------------- |
| /start  | Запуск бота     |
| /tasks  | Список задач    |
| /new    | Создание задачи |
| /help   | Справка         |

### Диалог создания задачи

```
/new
→ Название
→ Описание (/skip)
→ Категория
→ Приоритет (1–4)
→ Дедлайн (/skip)
```

## Разработка

### Локальный запуск без Docker

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

```bash
celery -A backend worker -l info
celery -A backend beat -l info
```

```bash
python -m bot.main
```

## Трудности и решения

### Кастомные Primary Keys

```python
def generate_custom_id():
    timestamp = int(time.time() * 1000)
    random_part = secrets.randbelow(10000)
    return f"{timestamp}{random_part:04d}"
```


**Проект полностью соответствует требованиям ТЗ**:

* Django + DRF
* Telegram Bot (Aiogram)
* Кастомные PK
* Часовой пояс America/Adak
* Celery + Redis
* Docker Compose
* Подробная документация
#!/bin/sh

# Ожидание доступности базы данных
echo "Ожидание PostgreSQL..."
while ! nc -z postgres 5432; do
  sleep 0.1
done
echo "PostgreSQL доступен"

# Применение миграций
echo "Применение миграций..."
python manage.py migrate --noinput

# Создание суперпользователя если нет
echo "Создание суперпользователя..."
python manage.py createsuperuser \
    --noinput \
    --username admin \
    --email admin@example.com || true

# Запуск сервера
echo "Запуск сервера..."
exec "$@"
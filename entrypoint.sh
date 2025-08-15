#!/bin/sh
set -e

# Выполняем миграции
alembic upgrade head

# Определяем команду запуска по умолчанию
CMD="uvicorn app.main:app --host 0.0.0.0 --port 8000"

# Запускаем команду с учетом переменной окружения APP_ENV
if [ "$APP_ENV" = "dev" ]; then
  CMD="$CMD --reload --use-colors"
elif [ "$APP_ENV" = "stage" ] || [ "$APP_ENV" = "prod" ]; then
  if [ -n "$WEB_CONCURRENCY" ]; then
    CMD="$CMD --workers $WEB_CONCURRENCY"
  fi
fi

# Выполняем команду
exec $CMD
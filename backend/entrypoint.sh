#!/bin/sh
set -eu

if [ "${RUN_MIGRATIONS:-true}" = "true" ]; then
  alembic -c /app/alembic.ini upgrade head
fi

WORKERS="${WEB_CONCURRENCY:-2}"
PORT="${PORT:-8000}"

exec uvicorn app.main:app --host 0.0.0.0 --port "$PORT" --workers "$WORKERS"

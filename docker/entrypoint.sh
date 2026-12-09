#!/bin/sh
# Wait for PostgreSQL, apply migrations, then run the given command.
set -e
if [ -n "$CPM_DB_HOST" ]; then
  echo "Waiting for PostgreSQL at $CPM_DB_HOST:${CPM_DB_PORT:-5432}..."
  python docker/wait_for_db.py
fi
if [ "${CPM_SKIP_MIGRATE:-0}" != "1" ]; then
  python manage.py migrate --noinput
fi
exec "$@"

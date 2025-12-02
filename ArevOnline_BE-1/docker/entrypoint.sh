#!/usr/bin/env bash
set -e

# Attendre la DB distante si renseignée
if [ -n "${DB_HOST}" ]; then
  echo "⏳ Waiting for DB at $DB_HOST:${DB_PORT:-3306}..."
  # simple loop (sans ping TCP fiable quand DB distante filtre), on attend 5s
  sleep 5
fi

# Migrations & collectstatic
python manage.py migrate --noinput
python manage.py collectstatic --noinput

# Lancer Gunicorn
exec gunicorn Arev_CSBE.wsgi:application \
  --bind 0.0.0.0:8000 \
  --workers 3 \
  --timeout 120

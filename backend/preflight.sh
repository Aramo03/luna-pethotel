#!/bin/sh
# Runs inside the new backend image before it replaces the live one.
# Checks production settings and rehearses migrations on a copy of the database.
set -eu

LIVE_DB="${DJANGO_DB_PATH:-/app/data/db.sqlite3}"
mkdir -p /tmp/preflight/media

if [ -f "$LIVE_DB" ]; then
  python - "$LIVE_DB" <<'PY'
import sqlite3
import sys

source = sqlite3.connect(sys.argv[1])
target = sqlite3.connect("/tmp/preflight/db.sqlite3")
source.backup(target)
target.close()
source.close()
PY
fi

export DJANGO_DB_PATH=/tmp/preflight/db.sqlite3
export DJANGO_MEDIA_ROOT=/tmp/preflight/media

python manage.py check --deploy --fail-level ERROR

if python manage.py migrate --check >/dev/null 2>&1; then
  echo "LUNA_MIGRATIONS_PENDING=0"
else
  echo "LUNA_MIGRATIONS_PENDING=1"
  python manage.py migrate --noinput
fi

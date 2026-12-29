#!/usr/bin/env bash
# CI only: deploys the production stack with throwaway secrets and a
# self-signed certificate, then proves that a broken release rolls back.
set -euo pipefail

APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$APP_DIR"

if [ "${CI:-}" != "true" ] || [ -f .env ]; then
  echo "This script is for CI only and must run in a clean checkout."
  exit 1
fi

export COMPOSE_PROJECT_NAME=luna-ci
HTTPS_PORT="${LUNA_HTTPS_PORT:-443}"
TMP="$(mktemp -d)"
MIGRATION="backend/hotel/migrations/9999_ci_rollback.py"

cleanup() {
  [ -f "$TMP/entrypoint.sh" ] && cp "$TMP/entrypoint.sh" backend/docker-entrypoint.sh
  rm -f "$MIGRATION" .env deploy/certs/fullchain.pem deploy/certs/privkey.pem
  rm -rf "$TMP"
}
trap cleanup EXIT

sed "s/^DJANGO_SECRET_KEY=.*/DJANGO_SECRET_KEY=$(openssl rand -hex 32)/" .env.example > .env
mkdir -p deploy/certs
MSYS_NO_PATHCONV=1 openssl req -x509 -newkey rsa:2048 -nodes -days 1 -subj "/CN=lunalove.pet" \
  -keyout deploy/certs/privkey.pem -out deploy/certs/fullchain.pem 2>/dev/null

echo "=== 1. Deploy with production settings ==="
bash scripts/deploy.sh

running_image() {
  docker inspect -f '{{.Image}}' "$(docker compose ps -q backend)"
}
applied_migrations() {
  docker compose exec -T backend python -c \
    "import sqlite3; print(sqlite3.connect('/app/data/db.sqlite3').execute('select count(*) from django_migrations').fetchone()[0])"
}

GOOD_IMAGE="$(running_image)"
GOOD_MIGRATIONS="$(applied_migrations)"

echo "=== 2. A broken release must roll back ==="
LATEST="$(basename "$(ls backend/hotel/migrations/0*.py | sort | tail -n 1)" .py)"
cat > "$MIGRATION" <<EOF
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("hotel", "$LATEST")]
    operations = [
        migrations.CreateModel(
            name="CiRollbackProbe",
            fields=[("id", models.AutoField(primary_key=True, serialize=False))],
        ),
    ]
EOF
cp backend/docker-entrypoint.sh "$TMP/entrypoint.sh"
sed -i 's/^exec gunicorn.*/exit 1/' backend/docker-entrypoint.sh

if LUNA_WAIT_SECONDS=60 bash scripts/deploy.sh > "$TMP/broken.log" 2>&1; then
  cat "$TMP/broken.log"
  echo "The broken release was deployed. Rollback test failed."
  exit 1
fi
if ! grep -q "Rollback complete" "$TMP/broken.log"; then
  cat "$TMP/broken.log"
  echo "Rollback did not complete."
  exit 1
fi

[ "$(running_image)" = "$GOOD_IMAGE" ] || { echo "Previous image was not restored."; exit 1; }
[ "$(applied_migrations)" = "$GOOD_MIGRATIONS" ] || { echo "Database was not restored."; exit 1; }
curl -fsk --resolve "lunalove.pet:$HTTPS_PORT:127.0.0.1" "https://lunalove.pet:$HTTPS_PORT/api/health/"
echo
echo "Rollback works: the previous release and database are back."

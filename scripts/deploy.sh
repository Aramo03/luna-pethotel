#!/usr/bin/env bash
set -euo pipefail

APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$APP_DIR"

if [ ! -f .env ]; then
  echo "Missing $APP_DIR/.env. Create it on the server before deploy."
  exit 1
fi

chmod 600 .env
mkdir -p deploy/certs deploy/certbot-www

if ! command -v docker >/dev/null 2>&1; then
  echo "Docker is not installed."
  exit 1
fi

docker compose up -d --build --remove-orphans
docker compose ps

for _ in $(seq 1 30); do
  if curl -fsS http://127.0.0.1/api/health/ >/dev/null; then
    echo "Luna is healthy."
    exit 0
  fi
  sleep 2
done

echo "Health check failed."
docker compose logs --tail=80
exit 1

#!/usr/bin/env bash
set -euo pipefail

APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$APP_DIR"

if [ "$(id -u)" -eq 0 ]; then
  if ! command -v docker >/dev/null 2>&1; then
    bash "$APP_DIR/scripts/bootstrap-server.sh"
  elif command -v ufw >/dev/null 2>&1; then
    ufw allow OpenSSH >/dev/null 2>&1 || true
    ufw allow 80/tcp >/dev/null 2>&1 || true
    ufw allow 443/tcp >/dev/null 2>&1 || true
  fi
fi

if [ ! -f .env ]; then
  if ! command -v openssl >/dev/null 2>&1; then
    echo "openssl is required to create the first .env file."
    exit 1
  fi
  SECRET="$(openssl rand -hex 32)"
  ADMIN_PASS="$(openssl rand -hex 12)"
  cat > .env <<EOF
DJANGO_DEBUG=0
DJANGO_SECRET_KEY=${SECRET}
DJANGO_ALLOWED_HOSTS=lunalove.pet,www.lunalove.pet,161.97.151.121,localhost,127.0.0.1
DJANGO_CSRF_TRUSTED_ORIGINS=https://lunalove.pet,https://www.lunalove.pet,http://lunalove.pet,http://www.lunalove.pet,http://161.97.151.121
DJANGO_CORS_ALLOWED_ORIGINS=https://lunalove.pet,https://www.lunalove.pet,http://lunalove.pet,http://www.lunalove.pet,http://161.97.151.121
LUNA_SITE_URL=http://lunalove.pet
DJANGO_SECURE_COOKIES=0
DJANGO_SUPERUSER_USERNAME=admin
DJANGO_SUPERUSER_EMAIL=admin@lunalove.pet
DJANGO_SUPERUSER_PASSWORD=${ADMIN_PASS}
EOF
  echo "Created $APP_DIR/.env with a generated admin password."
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
  if curl -fsSk https://127.0.0.1/api/health/ >/dev/null || curl -fsS http://127.0.0.1/api/health/ >/dev/null; then
    echo "Luna is healthy."
    exit 0
  fi
  sleep 2
done

echo "Health check failed."
docker compose logs --tail=80
exit 1

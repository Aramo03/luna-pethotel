#!/usr/bin/env bash
# Builds the new release, checks it, switches over, and rolls back on failure.
set -euo pipefail

APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$APP_DIR"

DOMAIN="${LUNA_DOMAIN:-lunalove.pet}"
HTTP_PORT="${LUNA_HTTP_PORT:-80}"
HTTPS_PORT="${LUNA_HTTPS_PORT:-443}"
WAIT_SECONDS="${LUNA_WAIT_SECONDS:-120}"
STATE_DIR="$APP_DIR/.release"
SERVICES=(backend web)

if [ "$(id -u)" -eq 0 ]; then
  if ! command -v docker >/dev/null 2>&1; then
    bash "$APP_DIR/scripts/bootstrap-server.sh"
  elif command -v ufw >/dev/null 2>&1; then
    ufw allow OpenSSH >/dev/null 2>&1 || true
    ufw allow 80/tcp >/dev/null 2>&1 || true
    ufw allow 443/tcp >/dev/null 2>&1 || true
  fi
fi

if ! command -v docker >/dev/null 2>&1; then
  echo "Docker is not installed."
  exit 1
fi

if [ ! -f .env ]; then
  if ! command -v openssl >/dev/null 2>&1; then
    echo "openssl is required to create the first .env file."
    exit 1
  fi
  SECRET="$(openssl rand -hex 32)"
  ADMIN_PASS="$(openssl rand -hex 12)"
  (umask 077; cat > .env <<EOF
DJANGO_DEBUG=0
DJANGO_SECRET_KEY=${SECRET}
DJANGO_ALLOWED_HOSTS=lunalove.pet,www.lunalove.pet,161.97.151.121,localhost,127.0.0.1
DJANGO_CSRF_TRUSTED_ORIGINS=https://lunalove.pet,https://www.lunalove.pet,http://lunalove.pet,http://www.lunalove.pet,http://161.97.151.121
DJANGO_CORS_ALLOWED_ORIGINS=https://lunalove.pet,https://www.lunalove.pet,http://lunalove.pet,http://www.lunalove.pet,http://161.97.151.121
LUNA_SITE_URL=http://lunalove.pet
DJANGO_SECURE_COOKIES=0
DJANGO_SECURE_SSL_REDIRECT=0
DJANGO_SUPERUSER_USERNAME=admin
DJANGO_SUPERUSER_EMAIL=admin@lunalove.pet
DJANGO_SUPERUSER_PASSWORD=${ADMIN_PASS}
EOF
  )
  echo "Created $APP_DIR/.env with a generated admin password."
fi

chmod 600 .env
mkdir -p deploy/certs deploy/certbot-www "$STATE_DIR"
chmod 700 "$STATE_DIR"

exec 9>"$STATE_DIR/lock"
if ! flock -n 9; then
  echo "Another deploy is already running."
  exit 1
fi

PROJECT="${COMPOSE_PROJECT_NAME:-$(basename "$APP_DIR" | tr '[:upper:]' '[:lower:]' | tr -cd 'a-z0-9_-')}"
export COMPOSE_PROJECT_NAME="$PROJECT"
STAMP="$(date -u +%Y%m%d-%H%M%S)"
CAN_ROLLBACK=0
SWITCHING=0
MIGRATIONS_PENDING=0

dbtool() {
  docker run --rm -i --network none \
    -v "${PROJECT}_luna_data:/data" \
    --entrypoint python "${PROJECT}-backend:rollback" - "$@" < "$APP_DIR/scripts/dbtool.py"
}

http_code() {
  if [ -f deploy/certs/fullchain.pem ] && [ -f deploy/certs/privkey.pem ]; then
    curl -sk -o /dev/null -w '%{http_code}' --max-time 10 \
      --resolve "$DOMAIN:$HTTPS_PORT:127.0.0.1" "https://$DOMAIN:$HTTPS_PORT$1" || true
  else
    curl -s -o /dev/null -w '%{http_code}' --max-time 10 \
      -H "Host: $DOMAIN" "http://127.0.0.1:$HTTP_PORT$1" || true
  fi
}

site_is_healthy() {
  local path code attempt
  for path in / /api/health/ /api/rooms/ /admin/login/; do
    for attempt in 1 2 3 4 5; do
      code="$(http_code "$path")"
      [ "$code" = "200" ] && break
      sleep 2
    done
    if [ "$code" != "200" ]; then
      echo "Check failed: $path returned HTTP $code"
      return 1
    fi
  done
}

start_release() {
  docker compose --project-directory "$APP_DIR" -f "$1" up -d --no-build \
    --force-recreate --remove-orphans --wait --wait-timeout "$WAIT_SECONDS" || return 1
  site_is_healthy
}

restore_image_tags() {
  local service tag
  for service in "${SERVICES[@]}"; do
    tag="$(cat "$STATE_DIR/$service.tag")"
    docker tag "${PROJECT}-${service}:rollback" "$tag" || return 1
  done
}

rollback() {
  echo "Deploy failed. Rolling back to the previous release."
  docker compose logs --tail=60 || true
  docker compose stop web backend || true
  if [ "$MIGRATIONS_PENDING" = "1" ]; then
    dbtool backup "$STAMP-failed" || true
    dbtool restore "$STAMP-before" || return 1
  fi
  restore_image_tags || return 1
  start_release "$STATE_DIR/docker-compose.yml" || return 1
  echo "Rollback complete. The previous release is live."
}

on_exit() {
  local status=$?
  trap - EXIT
  if [ "$SWITCHING" = "1" ]; then
    if [ "$CAN_ROLLBACK" = "1" ]; then
      rollback || echo "Rollback failed. Check 'docker compose logs' in $APP_DIR."
    else
      docker compose logs --tail=80 || true
    fi
    exit 1
  fi
  exit "$status"
}
trap on_exit EXIT

# Remember the images that are running now.
CAN_ROLLBACK=1
for service in "${SERVICES[@]}"; do
  container="$(docker ps -aq --filter "label=com.docker.compose.project=$PROJECT" \
    --filter "label=com.docker.compose.service=$service" \
    --filter "label=com.docker.compose.oneoff=False" | head -n 1)"
  if [ -z "$container" ]; then
    CAN_ROLLBACK=0
    break
  fi
  docker tag "$(docker inspect -f '{{.Image}}' "$container")" "${PROJECT}-${service}:rollback"
  docker inspect -f '{{.Config.Image}}' "$container" > "$STATE_DIR/$service.tag"
done
if [ "$CAN_ROLLBACK" = "1" ] && [ ! -f "$STATE_DIR/docker-compose.yml" ]; then
  cp docker-compose.yml "$STATE_DIR/docker-compose.yml"
fi

# Build and check while the current release keeps serving.
echo "Building the new release."
docker compose build

echo "Checking production settings and migrations."
if ! docker compose run --rm --no-deps -T --entrypoint sh backend /app/preflight.sh > "$STATE_DIR/preflight.log" 2>&1; then
  cat "$STATE_DIR/preflight.log"
  echo "Pre-deploy check failed. The live site was not changed."
  if [ "$CAN_ROLLBACK" = "1" ]; then restore_image_tags; fi
  exit 1
fi
cat "$STATE_DIR/preflight.log"
if grep -q '^LUNA_MIGRATIONS_PENDING=1' "$STATE_DIR/preflight.log"; then
  MIGRATIONS_PENDING=1
fi

if [ "$CAN_ROLLBACK" = "1" ]; then
  dbtool backup "$STAMP-before"
fi

echo "Switching to the new release."
SWITCHING=1
if ! start_release "$APP_DIR/docker-compose.yml"; then
  exit 1
fi
SWITCHING=0

cp docker-compose.yml "$STATE_DIR/docker-compose.yml"
if [ "$CAN_ROLLBACK" = "1" ]; then
  dbtool prune 10 || true
fi
docker compose ps
echo "Luna is healthy."

#!/usr/bin/env bash
set -euo pipefail

APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$APP_DIR"

DOMAIN="${DOMAIN:-lunalove.pet}"
EMAIL="${CERTBOT_EMAIL:-admin@lunalove.pet}"

mkdir -p deploy/certs deploy/certbot-www

docker run --rm \
  -v "$APP_DIR/deploy/certs:/etc/letsencrypt" \
  -v "$APP_DIR/deploy/certbot-www:/var/www/certbot" \
  certbot/certbot certonly \
  --webroot \
  --webroot-path /var/www/certbot \
  --email "$EMAIL" \
  --agree-tos \
  --no-eff-email \
  --non-interactive \
  -d "$DOMAIN" \
  -d "www.$DOMAIN"

# Certbot stores live files under /etc/letsencrypt/live/<domain>/ inside the mounted volume.
LIVE_DIR="$APP_DIR/deploy/certs/live/$DOMAIN"
if [ ! -f "$LIVE_DIR/fullchain.pem" ]; then
  echo "Certificate files were not created."
  exit 1
fi

cp -L "$LIVE_DIR/fullchain.pem" "$APP_DIR/deploy/certs/fullchain.pem"
cp -L "$LIVE_DIR/privkey.pem" "$APP_DIR/deploy/certs/privkey.pem"
chmod 644 "$APP_DIR/deploy/certs/fullchain.pem"
chmod 600 "$APP_DIR/deploy/certs/privkey.pem"

if grep -q '^DJANGO_SECURE_COOKIES=' .env; then
  sed -i 's/^DJANGO_SECURE_COOKIES=.*/DJANGO_SECURE_COOKIES=1/' .env
else
  echo "DJANGO_SECURE_COOKIES=1" >> .env
fi

if grep -q '^DJANGO_SECURE_SSL_REDIRECT=' .env; then
  sed -i 's/^DJANGO_SECURE_SSL_REDIRECT=.*/DJANGO_SECURE_SSL_REDIRECT=1/' .env
else
  echo "DJANGO_SECURE_SSL_REDIRECT=1" >> .env
fi

if grep -q '^LUNA_SITE_URL=' .env; then
  sed -i "s|^LUNA_SITE_URL=.*|LUNA_SITE_URL=https://$DOMAIN|" .env
else
  echo "LUNA_SITE_URL=https://$DOMAIN" >> .env
fi

docker compose up -d --force-recreate
echo "HTTPS is enabled for https://$DOMAIN"

#!/usr/bin/env bash
set -euo pipefail

APP_DIR="${APP_DIR:-/opt/luna}"

if [ "$(id -u)" -ne 0 ]; then
  echo "Run bootstrap as root."
  exit 1
fi

export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y ca-certificates curl gnupg ufw

if ! command -v docker >/dev/null 2>&1; then
  curl -fsSL https://get.docker.com | sh
fi

systemctl enable --now docker

ufw allow OpenSSH
ufw allow 80/tcp
ufw allow 443/tcp
ufw --force enable

mkdir -p "$APP_DIR/deploy/certs" "$APP_DIR/deploy/certbot-www"

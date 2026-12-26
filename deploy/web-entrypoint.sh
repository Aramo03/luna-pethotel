#!/bin/sh
set -eu

if [ -f /etc/nginx/certs/fullchain.pem ] && [ -f /etc/nginx/certs/privkey.pem ]; then
  cp /etc/nginx/luna-https.conf /etc/nginx/conf.d/default.conf
else
  cp /etc/nginx/luna-http.conf /etc/nginx/conf.d/default.conf
fi

exec nginx -g "daemon off;"

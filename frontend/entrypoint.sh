#!/bin/sh
# Replace the placeholder with the real BACKEND_URL env var at container start
# This is the pattern students learn: build once, configure at runtime via ConfigMap
BACKEND_URL="${BACKEND_URL:-http://localhost:8000}"

sed -i "s|__BACKEND_URL__|${BACKEND_URL}|g" /usr/share/nginx/html/index.html

echo "Backend URL set to: ${BACKEND_URL}"
exec nginx -g "daemon off;"

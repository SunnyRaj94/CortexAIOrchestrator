#!/bin/sh
# Replaces API_BASE_URL token inside HTML/JS templates to support runtime config
if [ -n "$API_BASE_URL" ]; then
  echo "Injecting runtime API base URL configuration: $API_BASE_URL"
  find /usr/share/nginx/html -type f \( -name "*.js" -o -name "*.html" \) -exec sed -i "s|window.ENV?.API_BASE_URL\|'mock'|\"$API_BASE_URL\"|g" {} +
fi

exec "$@"

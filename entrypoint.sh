#!/bin/sh
# Write dynamic target parameters directly to host configuration file on startup
echo "window.ENV = { API_BASE_URL: \"${BACKEND_API_URL:-mock}\" };" > /usr/share/nginx/html/env-config.js

exec "$@"

#!/bin/sh
set -eu

API_URL="${XENON_API_URL:-${NEXT_PUBLIC_API_URL:-}}"
DEMO_MODE="${XENON_DEMO_MODE:-${NEXT_PUBLIC_DEMO_MODE:-false}}"

cat > /app/public/runtime-config.js <<CONFIG
// Generated at container start
window.__XENON_CONFIG__ = {
  API_URL: '${API_URL}',
  DEMO_MODE: ${DEMO_MODE}
}
CONFIG

export PORT="${PORT:-3000}"
exec node server.js

#!/usr/bin/env bash
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

PY="$(command -v python3 || command -v python || true)"
if [ -z "$PY" ]; then
  echo "Python not found. Install it from https://python.org"
  exit 1
fi

if [ "$#" -gt 0 ]; then
  exec "$PY" "$DIR/server.py" "$@"
fi

echo ""
echo "=== CloudKeepAlive ==="
read -rp "Your website URL (e.g. https://my-app.onrender.com): " URL
if [ -z "$URL" ]; then
  echo "Error: URL cannot be empty."
  exit 1
fi
read -rp "Hours to keep awake [4]: " HOURS
HOURS=${HOURS:-4}

exec "$PY" "$DIR/server.py" "$URL" --duration "$HOURS"

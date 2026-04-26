#!/usr/bin/env bash
set -euo pipefail

if command -v python >/dev/null 2>&1; then
  python -m pytest -q
  exit 0
fi

if command -v npm >/dev/null 2>&1; then
  npm test
  exit 0
fi

echo "Neither pytest nor npm test is available in PATH"
exit 1

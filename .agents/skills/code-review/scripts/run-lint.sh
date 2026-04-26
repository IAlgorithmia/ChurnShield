#!/usr/bin/env bash
set -euo pipefail

# Run lint checks for JavaScript/TypeScript and Python if available.
if command -v npm >/dev/null 2>&1; then
  npm run lint
else
  echo "npm not found; skipping npm lint"
fi

if command -v python >/dev/null 2>&1 && [ -f "requirements.txt" ]; then
  python -m pip show ruff >/dev/null 2>&1 && python -m ruff check . || true
fi

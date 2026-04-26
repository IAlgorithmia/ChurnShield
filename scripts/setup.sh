#!/usr/bin/env bash
set -euo pipefail

PROJECT_NAME="ChurnShield"

printf "\n========================================\n"
printf "  %s Local Setup\n" "$PROJECT_NAME"
printf "========================================\n\n"

if ! command -v node >/dev/null 2>&1; then
  echo "Node.js is required (v18+). Install it from https://nodejs.org/"
  exit 1
fi

NODE_VERSION="$(node -v | sed 's/^v//')"
NODE_MAJOR="${NODE_VERSION%%.*}"
if [ "${NODE_MAJOR}" -lt 18 ]; then
  echo "Node.js v18 or newer is required. Found: v${NODE_VERSION}"
  exit 1
fi

if ! command -v npm >/dev/null 2>&1; then
  echo "npm is required but was not found in PATH."
  exit 1
fi

echo "Node.js detected: v${NODE_VERSION}"
echo "Installing frontend dependencies..."
npm --prefix frontend install

if [ ! -f ".env" ] && [ -f ".env.example" ]; then
  cp .env.example .env
  echo "Created .env from .env.example"
fi

if [ ! -f ".env.local" ] && [ -f ".env.example" ]; then
  cp .env.example .env.local
  echo "Created .env.local from .env.example"
fi

echo ""
echo "Setup complete."
echo "Next steps:"
echo "1) python -m pip install -r requirements.txt"
echo "2) python run.py --mode full"
echo "3) uvicorn backend.app:app --reload --port 8000"
echo "4) npm --prefix frontend run dev"

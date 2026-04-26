#!/usr/bin/env bash
set -euo pipefail

if command -v npm >/dev/null 2>&1; then
  npm --prefix frontend run lint
else
  echo "npm is required to run lint checks"
  exit 1
fi

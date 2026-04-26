#!/usr/bin/env bash
set -euo pipefail

# Prefer pytest for backend contracts and unit tests.
if command -v pytest >/dev/null 2>&1; then
  pytest -q
else
  echo "pytest not found in PATH"
  exit 1
fi

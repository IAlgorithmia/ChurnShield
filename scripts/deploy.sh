#!/usr/bin/env bash
set -euo pipefail

current_branch="$(git rev-parse --abbrev-ref HEAD)"
echo "Current branch: ${current_branch}"

if [ "${current_branch}" = "main" ] || [ "${current_branch}" = "develop" ]; then
  echo "Deployment checks must run from a feature/fix branch, not ${current_branch}."
  exit 1
fi

echo "Running test suite..."
npm test

echo "Running production build..."
npm run build

deploy_command="docker compose -f docker-compose.yml up -d --build"

echo ""
echo "Deploy command (review and run manually):"
echo "${deploy_command}"
echo ""
echo "✅ All checks passed. Run the command above to deploy."

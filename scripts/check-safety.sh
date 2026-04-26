#!/usr/bin/env bash
set -euo pipefail

command_input="${1:-}"

if [ -z "${command_input}" ] && [ ! -t 0 ]; then
  command_input="$(cat)"
fi

if [ -z "${command_input}" ]; then
  echo "ALLOW: empty command"
  exit 0
fi

normalized="$(echo "${command_input}" | tr '\n' ' ' | tr -s ' ')"

if echo "${normalized}" | grep -Eq 'rm[[:space:]]+-rf[[:space:]]+(/|~)([[:space:]]|$)'; then
  echo "BLOCKED: destructive remove command targeting root or home"
  exit 1
fi

if echo "${normalized}" | grep -Eq 'curl[[:space:]].*\|[[:space:]]*bash'; then
  echo "BLOCKED: piped install command (curl | bash)"
  exit 1
fi

if echo "${normalized}" | grep -Eq 'wget[[:space:]].*\|[[:space:]]*sh'; then
  echo "BLOCKED: piped install command (wget | sh)"
  exit 1
fi

if echo "${normalized}" | grep -Eq 'git[[:space:]]+push[[:space:]]+(-f|--force)([[:space:]]|$)'; then
  echo "BLOCKED: force push to protected branch policy"
  exit 1
fi

if echo "${normalized}" | grep -Eq 'git[[:space:]]+push[[:space:]]+origin[[:space:]]+main([[:space:]]|$)'; then
  echo "BLOCKED: push to protected branch main"
  exit 1
fi

if echo "${normalized}" | grep -Eq 'git[[:space:]]+push[[:space:]]+origin[[:space:]]+develop([[:space:]]|$)'; then
  echo "BLOCKED: push to protected branch develop"
  exit 1
fi

if echo "${normalized}" | grep -Eq '(>|>>|tee).*(^|[[:space:]])\.env(\.local)?([[:space:]]|$)'; then
  echo "BLOCKED: writing to .env or .env.local is not allowed"
  exit 1
fi

if echo "${normalized}" | grep -Eq 'cp[[:space:]].*[[:space:]]\.env(\.local)?([[:space:]]|$)'; then
  echo "BLOCKED: copying directly to .env or .env.local"
  exit 1
fi

echo "ALLOW"
exit 0

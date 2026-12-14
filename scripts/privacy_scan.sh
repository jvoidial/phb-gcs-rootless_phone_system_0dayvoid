#!/usr/bin/env bash
# Scan a tree for secrets and device identifiers before committing or sharing.
# Usage: privacy_scan.sh [DIR ...]   (default: current directory)
set -u

DIRS="${*:-.}"
status=0

check() {
  local label="$1" pattern="$2"
  local hits
  hits=$(grep -rInE "$pattern" $DIRS \
    --exclude-dir=.git --exclude-dir=node_modules --exclude-dir=__pycache__ \
    --exclude='*.pyc' 2>/dev/null | head -20)
  if [ -n "$hits" ]; then
    printf '\033[1;31m[FOUND]\033[0m %s\n%s\n' "$label" "$hits"
    status=1
  fi
}

check "GitHub token"        'gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}'
check "Private key"         'BEGIN (RSA|OPENSSH|EC|DSA|PGP) PRIVATE KEY'
check "AWS access key"      'AKIA[0-9A-Z]{16}'
check "IMEI (15 digits)"    '(^|[^0-9.])[0-9]{15}([^0-9.]|$)'
check "MAC address"         '([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}'
check "Hardcoded credential" '(password|passwd|api[_-]?key)[[:space:]]*[:=][[:space:]]*[A-Za-z0-9]{8,}'

if [ "$status" -eq 0 ]; then
  printf '\033[1;32m[clean]\033[0m no secrets or device identifiers found\n'
fi
exit "$status"

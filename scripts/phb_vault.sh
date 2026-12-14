#!/usr/bin/env bash
# Encrypt node state every PHB_VAULT_INTERVAL seconds and mirror to shared storage.
set -u

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1

PHB_HOME="${PHB_HOME:-$HOME/.phb}"
DEST="${PHB_VAULT_DIR:-/sdcard/PHB_VAULT}"
INTERVAL="${PHB_VAULT_INTERVAL:-86400}"
PY="${PHB_PYTHON:-$PHB_HOME/venv/bin/python}"
[ -x "$PY" ] || PY="$(command -v python3 || true)"
[ -n "$PY" ] || { echo "[vault] python3 not found"; exit 1; }
export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"

command -v termux-wake-lock >/dev/null 2>&1 && termux-wake-lock || true
mkdir -p "$PHB_HOME/vault" "$PHB_HOME/state"

while true; do
  ts="$(date +%Y%m%d_%H%M%S)"
  out="$PHB_HOME/vault/phb_${ts}.pmlq"
  if "$PY" -m phbsec.vault create "$out"; then
    if mkdir -p "$DEST" 2>/dev/null && cp "$out" "$DEST/" 2>/dev/null; then
      echo "[vault] copied to $DEST"
    else
      echo "[vault] shared storage unavailable; kept at $out"
    fi
    ls -1t "$PHB_HOME/vault"/*.pmlq 2>/dev/null | tail -n +8 | while read -r f; do rm -f "$f"; done
  else
    echo "[vault] backup failed"
  fi
  sleep "$INTERVAL"
done

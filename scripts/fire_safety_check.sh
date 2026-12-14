#!/usr/bin/env bash
# Fire safety check: security self-test, secret scan, and unit tests.
set -u

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PHB_HOME="${PHB_HOME:-$HOME/.phb}"
PY="${PHB_PYTHON:-$PHB_HOME/venv/bin/python}"
[ -x "$PY" ] || PY=python3
status=0

echo "[1/3] security self-test (geo RU/IR, Iron Dome, vault, identity, platforms)"
PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}" "$PY" -m phbsec.selftest || status=1

echo "[2/3] secret and device-identifier scan"
bash "$ROOT/scripts/privacy_scan.sh" "$ROOT" || status=1

echo "[3/3] unit tests"
(cd "$ROOT" && PYTHONPATH=. "$PY" -m unittest discover -s tests) || status=1

if [ "$status" -eq 0 ]; then
  echo "FIRE SAFETY: PASS"
else
  echo "FIRE SAFETY: FAIL"
fi
exit "$status"

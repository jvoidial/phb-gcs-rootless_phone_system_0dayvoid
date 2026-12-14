#!/usr/bin/env bash
# Compatibility scan: arch, environment, and optional tooling.
# Usage: compat_scan.sh
set -u

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PY="${PHB_PYTHON:-${PHB_HOME:-$HOME/.phb}/venv/bin/python}"
[ -x "$PY" ] || PY=python3

echo "PHB compatibility scan"
echo "kernel : $(uname -srm 2>/dev/null || echo unknown)"
echo "arch   : $(uname -m 2>/dev/null || echo unknown)"

case "$(uname -m 2>/dev/null)" in
  aarch64|arm64|armv7l|armv8l|x86_64|amd64) echo "arch   : supported" ;;
  *) echo "arch   : UNSUPPORTED (pure-Python may still run)" ;;
esac

if ! command -v "$PY" >/dev/null 2>&1; then
  echo "python : missing (install python3)"
  exit 1
fi

echo "python : $("$PY" -V 2>&1)"
PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}" "$PY" -m phbsec.environment

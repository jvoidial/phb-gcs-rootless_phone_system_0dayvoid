#!/usr/bin/env bash
# Run the shared PHB symbolic protocol from the edge-node repo.
set -u

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1

PHB_HOME="${PHB_HOME:-$HOME/.phb}"
PY="${PHB_PYTHON:-$PHB_HOME/venv/bin/python}"
[ -x "$PY" ] || PY="$(command -v python3 || true)"
[ -n "$PY" ] || { echo "[phb_symbolic] python3 not found" >&2; exit 1; }

exec "$PY" -m phb_symbolic "$@"

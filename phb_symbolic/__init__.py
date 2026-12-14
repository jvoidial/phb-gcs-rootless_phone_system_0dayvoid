# SPDX-License-Identifier: GPL-2.0-or-later
# Derived from jvoidial/void-ai-apk. See NOTICE and LICENSE.
"""Shared PHB symbolic protocol.

The protocol keeps the ritual vocabulary used by PHB God Code while mapping each
name to a deterministic software action. It does not claim physical, medical,
or supernatural effects.

Ported symbolic modules:
  * ``vortex.py``   from jvoidial/void-ai-apk ``godcode_vortex.py``
  * ``boundary.py`` from jvoidial/void-ai-apk ``pseudoscience.py``
  * ``terms.py``    from jvoidial/void-ai-apk ``symbolic_terms.py``
  * ``geometry.py`` is the bounded shape catalog used by the PHB layer.

Source: https://github.com/jvoidial/void-ai-apk (GPL-2.0-or-later).
"""

from __future__ import annotations

import hashlib
import json
import os
import platform
import secrets
import shutil
import sys
import time
from typing import Any

from . import boundary, geometry, terms, vortex

VERSION = "1.0"
SYMBOL = "🜁🜂🜃🜄⚛️♾️𓂀"
DISCLOSURE = (
    "Symbolic PHB protocol. Ritual names map to deterministic software actions. "
    "They are not physics, medicine, magic, a portal, a jinn, or evidence of "
    "consciousness. Vortex, geometry, and boundary outputs are bounded models."
)

COMMANDS: dict[str, dict[str, str]] = {
    "VORTEX": {
        "intent": "Return a deterministic PHB vortex snapshot.",
        "action": "Compute coherence, stability, portal, veil, energy, and voxels.",
    },
    "GEOMETRY": {
        "intent": "List the bounded symbolic geometry catalog.",
        "action": "Return shape families and dimensions.",
    },
    "CLASSIFY": {
        "intent": "Classify a magic, alchemy, or pseudoscience claim.",
        "action": "Return a boundary category and reason; never confirms the claim.",
    },
    "TERMS": {
        "intent": "Explain PHB symbolic terms.",
        "action": "Return the bounded vocabulary and disclosures.",
    },
    "PORTAL_OPEN": {
        "intent": "Report portal and mesh ingress state.",
        "action": "Return tunnel URL, mesh URL, and a symbolic portal label.",
    },
    "HEAL_START": {
        "intent": "Run a local health check.",
        "action": "Check supplied health flags and return a repair report.",
    },
    "SCAN_ENV": {
        "intent": "Scan the local node environment.",
        "action": "Return Python, platform, writable paths, and available tools.",
    },
    "SUMMON_JINN": {
        "intent": "Emit a symbolic beacon.",
        "action": "Return a hash beacon and the PHB symbol; no entity is invoked.",
    },
    "CLEANSE_KEYS": {
        "intent": "Rotate an ephemeral process token.",
        "action": "Return a new token fingerprint; persistent keys are untouched.",
    },
    "IMMORTALITY_ON": {
        "intent": "Report supervisor availability.",
        "action": "Check wake-lock and PM2 availability; no immortality is promised.",
    },
}

_ALIASES = {
    "PORTAL": "PORTAL_OPEN",
    "HEAL": "HEAL_START",
    "SCAN": "SCAN_ENV",
    "JINN": "SUMMON_JINN",
    "CLEANSE": "CLEANSE_KEYS",
    "IMMORTALITY": "IMMORTALITY_ON",
    "GEOMETRIES": "GEOMETRY",
}


def _ctx(context: dict[str, Any] | None) -> dict[str, Any]:
    return dict(context or {})


def _env(context: dict[str, Any]) -> dict[str, Any]:
    home = os.path.expanduser(os.environ.get("PHB_HOME", "~/.phb"))
    tools = (
        "python3", "pip", "node", "npm", "pm2", "ipfs", "cloudflared",
        "curl", "ssh", "termux-wake-lock",
    )
    return {
        "python": sys.version.split()[0],
        "platform": platform.system(),
        "machine": platform.machine(),
        "cwd": os.getcwd(),
        "phb_home": home,
        "phb_home_writable": os.access(home, os.W_OK) if os.path.isdir(home) else False,
        "tools": {name: bool(shutil.which(name)) for name in tools},
        "repo": context.get("repo", "phb"),
    }


def _portal(context: dict[str, Any]) -> dict[str, Any]:
    packet = vortex.snapshot(
        seed=str(context.get("seed", "portal"))[:120],
        steps=12,
        attempts=2,
    )
    tunnel = str(context.get("tunnel_url") or "").strip()
    mesh = str(context.get("mesh_url") or "").strip()
    return {
        "command": "PORTAL_OPEN",
        "status": "open" if tunnel or mesh else "local",
        "tunnel_url": tunnel,
        "mesh_url": mesh,
        "portal": packet["portal"],
        "veil": packet["veil"]["phase"],
        "note": "Ingress status only. No physical portal is opened.",
    }


def _heal(context: dict[str, Any]) -> dict[str, Any]:
    checks = context.get("checks")
    if isinstance(checks, dict):
        result = {str(k): bool(v) for k, v in checks.items()}
        ok = all(result.values())
    else:
        result = {"healthy": bool(context.get("healthy", True))}
        ok = result["healthy"]
    return {
        "command": "HEAL_START",
        "ok": ok,
        "checks": result,
        "status": "nominal" if ok else "attention",
        "note": "Local health check only. No medical claim is made.",
    }


def _jinn(context: dict[str, Any]) -> dict[str, Any]:
    seed = f"{context.get('repo', 'phb')}:{time.time_ns()}:{os.getpid()}".encode()
    return {
        "command": "SUMMON_JINN",
        "status": "beacon",
        "beacon": hashlib.sha256(seed).hexdigest()[:32],
        "symbol": SYMBOL,
        "note": "Symbolic beacon only. No entity is invoked.",
    }


def _cleanse(context: dict[str, Any]) -> dict[str, Any]:
    token = secrets.token_hex(16)
    return {
        "command": "CLEANSE_KEYS",
        "status": "rotated",
        "fingerprint": hashlib.sha256(token.encode()).hexdigest()[:16],
        "persisted": False,
        "note": "Ephemeral process token only. Persistent identity keys are untouched.",
    }


def _immortality(context: dict[str, Any]) -> dict[str, Any]:
    wake = bool(context.get("wake_lock")) or bool(shutil.which("termux-wake-lock"))
    pm2 = bool(context.get("pm2")) or bool(shutil.which("pm2"))
    return {
        "command": "IMMORTALITY_ON",
        "wake_lock": wake,
        "pm2": pm2,
        "status": "ready" if wake or pm2 else "manual",
        "note": "Supervisor availability only. No immortality is promised.",
    }


def describe() -> dict[str, Any]:
    return {
        "protocol": "phb-symbolic",
        "version": VERSION,
        "symbol": SYMBOL,
        "disclosure": DISCLOSURE,
        "commands": [
            {"name": name, **meta} for name, meta in COMMANDS.items()
        ],
        "geometries": geometry.scan(),
        "vortex_disclosure": vortex.DISCLOSURE,
        "boundary_disclosure": boundary.DISCLOSURE,
        "source": "jvoidial/void-ai-apk (GPL-2.0-or-later)",
    }


def execute(command: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
    key = str(command or "").strip().upper().replace("-", "_").replace(" ", "_")
    key = _ALIASES.get(key, key)
    ctx = _ctx(context)
    try:
        if key == "VORTEX":
            result = vortex.snapshot(
                seed=ctx.get("seed", "phb"),
                steps=ctx.get("steps", 60),
                attempts=ctx.get("attempts", 20),
            )
        elif key == "GEOMETRY":
            result = geometry.scan()
        elif key == "CLASSIFY":
            result = boundary.classify(ctx.get("text", ""))
        elif key == "TERMS":
            result = {"text": terms.text(), "terms": list(terms.TERMS)}
        elif key == "PORTAL_OPEN":
            result = _portal(ctx)
        elif key == "HEAL_START":
            result = _heal(ctx)
        elif key == "SCAN_ENV":
            result = _env(ctx)
        elif key == "SUMMON_JINN":
            result = _jinn(ctx)
        elif key == "CLEANSE_KEYS":
            result = _cleanse(ctx)
        elif key == "IMMORTALITY_ON":
            result = _immortality(ctx)
        else:
            return {
                "ok": False,
                "error": "unknown_command",
                "command": key,
                "available": sorted(COMMANDS),
            }
        result.setdefault("ok", True)
        result["symbolic"] = True
        return result
    except Exception as exc:
        return {
            "ok": False,
            "error": type(exc).__name__,
            "detail": str(exc),
            "command": key,
        }


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0].lower() in ("describe", "help", "-h", "--help"):
        print(json.dumps(describe(), indent=2, ensure_ascii=False))
        return 0
    command = args[0]
    text = " ".join(args[1:]).strip()
    context: dict[str, Any] = {"repo": "phb"}
    if text:
        context["text"] = text
    print(json.dumps(execute(command, context), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

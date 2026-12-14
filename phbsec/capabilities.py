"""Cross-platform capability model.

Reports what a device can do. It only detects privileges; it never escalates
them. Sandboxed platforms such as iOS report client-only capabilities.
"""

from __future__ import annotations

import json
import os
import platform
import sys

from .environment import report


def is_ios() -> bool:
    if os.environ.get("PHB_IOS") == "1":
        return True
    return sys.platform == "darwin" and "iphone" in platform.platform().lower()


def platform_name() -> str:
    if is_ios():
        return "ios"
    r = report()
    if r["termux"]:
        return "android-termux"
    if r["proot"]:
        return "proot-debian"
    if sys.platform == "darwin":
        return "macos"
    if sys.platform.startswith("win"):
        return "windows"
    return "linux"


def capabilities() -> dict:
    r = report()
    name = platform_name()
    ios = name == "ios"
    notes = []
    if ios:
        notes.append("iOS/iPadOS cannot run background daemons; use the PWA client with a relay node")
    if r["termux"] and not r["proot"]:
        notes.append("Termux native: sqlite-vec needs proot Debian")
    if r["root"]:
        notes.append("root detected; no feature requires it")
    elif not ios:
        notes.append("rootless; all core features available")

    return {
        "platform": name,
        "privilege": "admin" if r["root"] else "user",
        "root": r["root"],
        "node": not ios,
        "client": True,
        "features": {
            "mesh": True,
            "api": True,
            "sqlite_vec": not (r["termux"] and not r["proot"]),
            "wake_lock": r["tools"].get("termux-wake-lock", False),
            "background": not ios,
            "post_quantum": True,
        },
        "notes": notes,
    }


def main() -> int:
    print(json.dumps(capabilities(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Environment detection for PHB nodes.

Runs in Termux, proot Debian, and plain Linux. Root is optional: nothing here
grants root, and no ``su`` command is executed because that would trigger a
prompt. Set ``PHB_ROOT=1`` when the shell is already rooted.
"""

from __future__ import annotations

import json
import os
import platform
import shutil
import sys

SUPPORTED_ARCH = {"aarch64", "arm64", "x86_64", "amd64", "armv7l", "armv8l"}
TOOLS = ["python3", "pip", "node", "npm", "pm2", "ipfs", "curl", "ssh", "su", "termux-wake-lock"]


def phb_home() -> str:
    return os.path.expanduser(os.environ.get("PHB_HOME", "~/.phb"))


def arch() -> str:
    return platform.machine().lower()


def in_termux() -> bool:
    if os.environ.get("PHB_TERMUX") == "1":
        return True
    return "com.termux" in os.environ.get("PREFIX", "") or os.path.isdir(
        "/data/data/com.termux/files/usr"
    )


def in_proot() -> bool:
    return bool(os.environ.get("PROOT_TMP_DIR")) or os.environ.get("PHB_PROOT") == "1"


def is_root() -> bool:
    return os.geteuid() == 0 or os.environ.get("PHB_ROOT", "").lower() in ("1", "true", "yes")


def tools() -> dict:
    return {name: bool(shutil.which(name)) for name in TOOLS}


def _writable(path: str) -> bool:
    target = path
    while target and not os.path.exists(target):
        parent = os.path.dirname(target)
        if parent == target:
            break
        target = parent
    return os.access(target, os.W_OK) if target else False


def report() -> dict:
    a = arch()
    t = tools()
    root = is_root()
    termux, proot = in_termux(), in_proot()
    home = phb_home()

    recommendations = []
    if a not in SUPPORTED_ARCH:
        recommendations.append(f"unsupported CPU arch {a}; expected aarch64/armv7/x86_64")
    if termux and not proot:
        recommendations.append("Termux native: core mesh/engine/API run; sqlite-vec needs proot Debian")
    if proot:
        recommendations.append("proot Debian: use the venv created by setup_phb.sh")
    if not t.get("python3"):
        recommendations.append("python3 missing; run pkg install python (Termux) or apt install python3")
    if not t.get("termux-wake-lock"):
        recommendations.append("termux-wake-lock missing; install Termux:API to survive suspend")
    if root:
        recommendations.append("root shell detected; services do not require root")
    else:
        recommendations.append("rootless mode; all core features work without root")

    return {
        "python": sys.version.split()[0],
        "arch": a,
        "arch_ok": a in SUPPORTED_ARCH,
        "termux": termux,
        "proot": proot,
        "root": root,
        "mode": "root" if root else "rootless",
        "phb_home": home,
        "phb_home_writable": _writable(home),
        "tools": t,
        "recommendations": recommendations,
    }


def main() -> int:
    print(json.dumps(report(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

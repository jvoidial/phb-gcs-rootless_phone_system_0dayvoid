"""Country-level IP filtering for Iron Dome.

Loads CIDR lists from ~/.phb/state/geoip/<cc>.txt (one network per line, for
example from ipdeny.com) and reports whether an address falls inside a blocked
country.

This is range-based filtering, not a live GeoIP lookup: it only knows the
countries you loaded, needs periodic refreshes, is bypassed by VPNs/proxies,
and can block legitimate users behind shared or mis-mapped ranges.
"""

from __future__ import annotations

import ipaddress
import os
import threading

HOME = os.path.expanduser(os.environ.get("PHB_HOME", "~/.phb"))
_lock = threading.RLock()
_cache: dict[str, tuple[float, tuple]] = {}


def _dir() -> str:
    return os.path.expanduser(
        os.environ.get("PHB_GEOIP_DIR", os.path.join(HOME, "state", "geoip"))
    )


def enabled() -> bool:
    return os.environ.get("PHB_GEO_BLOCK", "").lower() in ("1", "true", "yes")


def blocked_countries() -> list[str]:
    if not enabled():
        return []
    raw = os.environ.get("PHB_GEO_BLOCK_COUNTRIES", "")
    return [c.strip().upper() for c in raw.split(",") if c.strip()]


def _load(cc: str) -> tuple:
    path = os.path.join(_dir(), f"{cc.lower()}.txt")
    try:
        mtime = os.path.getmtime(path)
    except OSError:
        return ()
    with _lock:
        cached = _cache.get(path)
        if cached and cached[0] == mtime:
            return cached[1]
        networks = []
        try:
            with open(path, "r", encoding="utf-8") as fh:
                for line in fh:
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    try:
                        networks.append(ipaddress.ip_network(line, strict=False))
                    except ValueError:
                        continue
        except OSError:
            networks = []
        _cache[path] = (mtime, tuple(networks))
        return tuple(networks)


def is_geo_blocked(ip: str) -> bool:
    if not enabled():
        return False
    try:
        addr = ipaddress.ip_address((ip or "").strip())
    except ValueError:
        return False
    for cc in blocked_countries():
        for network in _load(cc):
            if addr in network:
                return True
    return False


def clear_cache() -> None:
    with _lock:
        _cache.clear()

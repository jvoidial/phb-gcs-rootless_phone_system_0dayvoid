"""Python-level firewall for the PHB node.

Blocks hostile source addresses at the application layer, which keeps working
even when the API is exposed through a public tunnel. State lives in
~/.phb/state/blocked_ips.txt (one address or CIDR per line). An opt-in socket
guard refuses outbound connections to blocked hosts.
"""

from __future__ import annotations

import ipaddress
import os
import threading
import time
from collections import defaultdict, deque

HOME = os.path.expanduser(os.environ.get("PHB_HOME", "~/.phb"))
_lock = threading.RLock()
_hits = defaultdict(deque)

RATE_LIMIT = int(os.environ.get("PHB_RATE_LIMIT", "120"))
RATE_WINDOW = float(os.environ.get("PHB_RATE_WINDOW", "60"))


def _path() -> str:
    return os.path.expanduser(
        os.environ.get("PHB_BLOCKLIST", os.path.join(HOME, "state", "blocked_ips.txt"))
    )


def blocked_ips() -> list[str]:
    try:
        with open(_path(), "r", encoding="utf-8") as fh:
            return [line.strip() for line in fh if line.strip() and not line.startswith("#")]
    except Exception:
        return []


def block_ip(ip: str, reason: str = "") -> bool:
    ip = (ip or "").strip()
    if not ip:
        return False
    with _lock:
        if ip in blocked_ips():
            return False
        path = _path()
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(ip + "\n")
    return True


def unblock_ip(ip: str) -> bool:
    with _lock:
        path = _path()
        if not os.path.exists(path):
            return False
        keep = [entry for entry in blocked_ips() if entry != ip]
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(keep) + ("\n" if keep else ""))
    return True


def is_blocked(ip: str) -> bool:
    ip = (ip or "").strip()
    if not ip:
        return False
    entries = blocked_ips()
    if ip in entries:
        return True
    try:
        addr = ipaddress.ip_address(ip)
    except ValueError:
        return False
    for entry in entries:
        try:
            if "/" in entry and addr in ipaddress.ip_network(entry, strict=False):
                return True
        except ValueError:
            continue
    return False


def rate_limited(ip: str) -> bool:
    now = time.time()
    queue = _hits[ip]
    while queue and queue[0] < now - RATE_WINDOW:
        queue.popleft()
    queue.append(now)
    if len(_hits) > 4096:
        _prune_hits()
    return len(queue) > RATE_LIMIT


def _prune_hits() -> None:
    cutoff = time.time() - RATE_WINDOW
    with _lock:
        for ip in list(_hits):
            queue = _hits[ip]
            while queue and queue[0] < cutoff:
                queue.popleft()
            if not queue:
                del _hits[ip]


def client_ip(request) -> str:
    """Resolve the real client address, honoring X-Forwarded-For only from
    explicitly trusted proxies (needed behind SSH tunnels)."""
    peer = request.client.host if request.client else "unknown"
    if os.environ.get("PHB_TRUST_PROXY", "").lower() in ("1", "true", "yes"):
        allowed = {
            p.strip()
            for p in os.environ.get("PHB_TRUSTED_PROXIES", "127.0.0.1,::1").split(",")
            if p.strip()
        }
        if peer in allowed:
            forwarded = request.headers.get("x-forwarded-for", "")
            if forwarded:
                return forwarded.split(",")[0].strip()
    return peer


try:
    from starlette.middleware.base import BaseHTTPMiddleware
    from starlette.responses import JSONResponse

    class IronDomeMiddleware(BaseHTTPMiddleware):
        """Reject blocked clients and auto-block request floods."""

        async def dispatch(self, request, call_next):
            ip = client_ip(request)
            if is_blocked(ip):
                return JSONResponse({"error": "blocked", "ip": ip}, status_code=403)
            try:
                from . import geoip

                if geoip.is_geo_blocked(ip):
                    return JSONResponse({"error": "geo_blocked", "ip": ip}, status_code=403)
            except Exception:
                pass
            if rate_limited(ip):
                block_ip(ip, "rate-limit")
                return JSONResponse({"error": "rate_limited", "ip": ip}, status_code=429)
            return await call_next(request)

except Exception:
    # Starlette is only needed when the firewall fronts the HTTP API.
    pass


def install_socket_guard() -> bool:
    """Opt-in: refuse outbound TCP connections to blocked addresses."""
    import socket

    original = socket.create_connection

    def guarded(address, *args, **kwargs):
        host = address[0] if isinstance(address, (tuple, list)) and address else address
        if is_blocked(str(host)):
            raise PermissionError(f"Iron Dome blocked outbound connection to {host}")
        return original(address, *args, **kwargs)

    socket.create_connection = guarded
    return True

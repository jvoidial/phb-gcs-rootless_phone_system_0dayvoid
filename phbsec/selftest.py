"""Offline security self-test.

Covers geo-blocking (RU/IR samples), Iron Dome, the vault, identity signatures,
and the Android/iOS capability split. Run with ``python -m phbsec.selftest``.
"""

from __future__ import annotations

import json
import os
import tempfile

from . import capabilities, environment, geoip, irondome, pqid, vault

RU_SAMPLES = ["5.8.0.1", "95.24.1.1", "77.88.1.1", "2a00:1fa0::1"]
IR_SAMPLES = ["2.144.0.1", "5.22.0.1", "78.38.0.1", "2a01:5ec0::1"]
ALLOWED_SAMPLES = ["8.8.8.8", "1.1.1.1"]


def _set(env: dict) -> dict:
    saved = {key: os.environ.get(key) for key in env}
    for key, value in env.items():
        if value is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = value
    return saved


def _restore(saved: dict) -> None:
    for key, value in saved.items():
        if value is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = value


def run() -> dict:
    checks = []

    def add(name: str, ok: bool, detail: str = "") -> None:
        checks.append({"check": name, "ok": bool(ok), "detail": detail})

    with tempfile.TemporaryDirectory() as tmp:
        geo_dir = os.path.join(tmp, "geo")
        os.makedirs(geo_dir)
        with open(os.path.join(geo_dir, "ru.txt"), "w", encoding="utf-8") as fh:
            fh.write("5.8.0.0/16\n95.24.0.0/13\n77.88.0.0/18\n2a00:1fa0::/29\n")
        with open(os.path.join(geo_dir, "ir.txt"), "w", encoding="utf-8") as fh:
            fh.write("2.144.0.0/14\n5.22.0.0/16\n78.38.0.0/15\n2a01:5ec0::/32\n")

        saved = _set({
            "PHB_GEO_BLOCK": "1",
            "PHB_GEO_BLOCK_COUNTRIES": "RU,IR",
            "PHB_GEOIP_DIR": geo_dir,
        })
        geoip.clear_cache()
        try:
            for ip in RU_SAMPLES:
                add(f"geo.ru {ip}", geoip.is_geo_blocked(ip))
            for ip in IR_SAMPLES:
                add(f"geo.ir {ip}", geoip.is_geo_blocked(ip))
            for ip in ALLOWED_SAMPLES:
                add(f"geo.allow {ip}", not geoip.is_geo_blocked(ip))
        finally:
            _restore(saved)
            geoip.clear_cache()

        blocklist = os.path.join(tmp, "blocked_ips.txt")
        saved = _set({"PHB_BLOCKLIST": blocklist})
        try:
            irondome.block_ip("192.0.2.9")
            irondome.block_ip("198.51.100.0/24")
            add("dome.exact", irondome.is_blocked("192.0.2.9"))
            add("dome.cidr", irondome.is_blocked("198.51.100.7"))
            add("dome.allowed", not irondome.is_blocked("203.0.113.7"))
            irondome.unblock_ip("192.0.2.9")
            add("dome.unblock", not irondome.is_blocked("192.0.2.9"))
        finally:
            _restore(saved)

    phrase = b"fire-safety-passphrase"
    blob = vault.encrypt_bytes(b"top secret", phrase)
    add("vault.roundtrip", vault.decrypt_bytes(blob, phrase) == b"top secret")
    try:
        vault.decrypt_bytes(blob, b"wrong")
        add("vault.wrong_key_rejected", False, "decrypted with the wrong key")
    except Exception:
        add("vault.wrong_key_rejected", True)

    identity = pqid.generate()
    signature = pqid.sign(identity, b"hello")
    add("identity.verify", pqid.verify(identity, b"hello", signature), identity["algo"])
    add("identity.tamper_rejected", not pqid.verify(identity, b"hell0", signature))

    saved = _set({"PHB_TERMUX": "1", "PHB_IOS": None, "PHB_ROOT": None})
    try:
        report = environment.report()
        add("platform.android", report["termux"] and not report["root"], report["arch"])
    finally:
        _restore(saved)

    saved = _set({"PHB_IOS": "1"})
    try:
        caps = capabilities.capabilities()
        add("platform.ios_client", caps["platform"] == "ios" and caps["client"] and not caps["node"])
    finally:
        _restore(saved)

    return {"ok": all(c["ok"] for c in checks), "checks": checks}


def main() -> int:
    report = run()
    print(json.dumps(report, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

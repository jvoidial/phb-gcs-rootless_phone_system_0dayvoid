# PHB Edge Node Security

Application-layer firewall, post-quantum identity, and encrypted dead-drop
backups for the PHB mesh.

## Install

```bash
pkg install python -y                # Termux
cd phb-gcs-rootless_phone_system_0dayvoid
pip install -r requirements.txt      # PyNaCl
```

## Components

* `phbsec/irondome.py` — IP blocklist (single addresses and CIDR), per-IP rate
  limiting, Starlette middleware (`IronDomeMiddleware`), and an opt-in outbound
  `install_socket_guard()`.
* `phbsec/pqid.py` — Dilithium (ML-DSA) keypair and signatures through `liboqs`
  when present, Ed25519 fallback otherwise. `generate()`, `sign()`, `verify()`.
* `phbsec/vault.py` — ChaCha20-Poly1305 container (`PHBV1`), scrypt-derived key,
  tar-based backup and restore.
* `phb_symbolic/` — bounded vortex, geometry, boundary, and ritual command layer
  shared with the other PHB repos.

## Symbolic protocol

Ritual names map to deterministic local actions. The layer does not claim
physical, medical, magical, or supernatural effects.

```bash
python3 -m phb_symbolic describe
python3 -m phb_symbolic vortex
bash scripts/phb_symbolic.sh classify "quantum healing"
```

See [docs/SYMBOLIC_PROTOCOL.md](docs/SYMBOLIC_PROTOCOL.md).

## Vault

```bash
# 24h encrypted backup of ~/.phb/state + ~/.phb/keys to ~/.phb/vault/*.pmlq
python3 -m phbsec.vault create
# restore on a new device
python3 -m phbsec.vault restore backup.pmlq /tmp/restored
```

The key comes from `PHB_VAULT_PASSPHRASE`, or is generated once at
`~/.phb/keys/vault.key` (mode 0600) so unattended backups work.

`scripts/phb_vault.sh` runs the backup every `PHB_VAULT_INTERVAL` seconds
(default 86400), mirrors `.pmlq` files to `/sdcard/PHB_VAULT` when available, and
keeps the newest seven.

## Dead drop

```bash
python3 scripts/dead_drop.py     # encrypt + pin to IPFS, records the CID
```

Requires a local IPFS daemon (`ipfs daemon`) reachable at `PHB_IPFS_API`
(default `http://127.0.0.1:5001`). The CID is written to
`~/.phb/state/deaddrop.json` so the node can be restored on another device.

## Geo-blocking (optional)

Blocks client IPs by country at the API middleware. Lists are plain CIDR files,
so you control exactly what is blocked.

```bash
bash scripts/fetch_geoip.sh RU IR        # IPv4 + IPv6 ranges to ~/.phb/state/geoip
export PHB_GEO_BLOCK=1
export PHB_GEO_BLOCK_COUNTRIES=RU,IR
```

Blocked clients get `403 {"error": "geo_blocked"}`. This is range-based and
best-effort: VPNs and proxies bypass it, and shared ranges can affect legitimate
users. Refresh the lists periodically.

Run the whole security drill:

```bash
bash scripts/fire_safety_check.sh
```

It checks RU/IR ranges, Iron Dome, the vault, identity signatures, the
Android/iOS role split, secrets, and the test suite.

```bash
scripts/fetch_geoip.sh RU IR          # download IPv4 ranges to ~/.phb/state/geoip
PHB_GEO_BLOCK=1 PHB_GEO_BLOCK_COUNTRIES=RU,IR uvicorn main:app --port 8000
```

The bundled PM2 ecosystem already enables RU and IR and sets
`PHB_TRUST_PROXY=1`, so when the API runs behind the localhost.run tunnel the
real client IP is taken from `X-Forwarded-For` (only from the trusted proxy
`127.0.0.1`/`::1`). Without that, every tunneled request looks like loopback and
country filtering cannot work.

Limits to understand before relying on it:

* It is **range-based**, not a live GeoIP lookup. It only knows the lists you
  fetched and they drift, so refresh them regularly.
* **VPNs and proxies bypass it**, and shared or mis-mapped ranges can block
  legitimate users. Treat it as one layer, not a guarantee.
* Blocking is country-level; it does not identify individuals.

## Privacy scan

```bash
scripts/privacy_scan.sh ~/phb_live
```

Flags GitHub tokens, private keys, AWS keys, IMEI-like 15-digit numbers, MAC
addresses, and hardcoded credentials. Run it before committing or sharing logs.

## Compatibility

```bash
scripts/compat_scan.sh
```

Reports CPU arch, Termux/proot/root mode, and available tools. Root is detected
only; the stack never runs `su` or changes system state. Core features work
rootless on Termux native, proot Debian, and plain Linux.

`phbsec.capabilities` reports the node/client role for each platform, including
the iOS client-only case. It detects privileges and never escalates them.

## Hardening

* The mesh `/phb/push` endpoint is rate limited (`PHB_MESH_RATE`, default
  240 requests/minute/IP) and caps bodies at 1 MB.
* Vault restore rejects archive members that would escape the target directory.
* Rate-limit state is pruned so it cannot grow without bound.

## Capability notes

* Ed25519 identity and the ChaCha20 vault are pure Python + PyNaCl and run on
  bare Termux.
* Dilithium needs the `liboqs` C library compiled first (see
  `requirements.txt`); without it, identities fall back to Ed25519.
* This package contains no rooting or exploit tooling.

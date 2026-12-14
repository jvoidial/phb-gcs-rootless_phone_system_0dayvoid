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

## Capability notes

* Ed25519 identity and the ChaCha20 vault are pure Python + PyNaCl and run on
  bare Termux.
* Dilithium needs the `liboqs` C library compiled first (see
  `requirements.txt`); without it, identities fall back to Ed25519.
* This package contains no rooting or exploit tooling.

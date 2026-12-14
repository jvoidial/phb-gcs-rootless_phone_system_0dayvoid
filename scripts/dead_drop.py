#!/usr/bin/env python3
"""Encrypted dead-drop backup to IPFS.

Creates a vault backup and pins it through the local IPFS HTTP API, then records
the CID so the node's state can be restored on another device.
"""

import json
import os
import sys
import time
import urllib.request
import uuid

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from phbsec.vault import HOME, create_backup

IPFS_API = os.environ.get("PHB_IPFS_API", "http://127.0.0.1:5001")


def add_to_ipfs(path: str) -> str:
    with open(path, "rb") as fh:
        data = fh.read()
    boundary = "----phb" + uuid.uuid4().hex
    head = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{os.path.basename(path)}"\r\n'
        "Content-Type: application/octet-stream\r\n\r\n"
    ).encode()
    tail = f"\r\n--{boundary}--\r\n".encode()
    body = head + data + tail
    req = urllib.request.Request(
        IPFS_API.rstrip("/") + "/api/v0/add?pin=true",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        last = resp.read().decode().strip().splitlines()[-1]
    return json.loads(last)["Hash"]


def main() -> int:
    out = os.path.join(HOME, "vault", f"dead_drop_{int(time.time())}.pmlq")
    try:
        create_backup(out)
        cid = add_to_ipfs(out)
    except Exception as exc:
        print(f"[dead-drop] failed: {exc}", file=sys.stderr)
        return 1

    record = {
        "cid": cid,
        "file": out,
        "ts": time.time(),
        "gateway": os.environ.get("PHB_IPFS_GATEWAY", ""),
    }
    dest = os.path.join(HOME, "state", "deaddrop.json")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as fh:
        json.dump(record, fh, indent=2)
    print(json.dumps(record))
    return 0


if __name__ == "__main__":
    sys.exit(main())

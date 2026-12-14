"""ChaCha20-Poly1305 vault for encrypted node backups.

Container layout: b"PHBV1" | version(1) | salt(16) | nonce(24) | ciphertext.
The key is scrypt-derived from a passphrase taken from PHB_VAULT_PASSPHRASE or an
auto-generated key file at ~/.phb/keys/vault.key (mode 0600).
"""

from __future__ import annotations

import base64
import hashlib
import io
import os
import sys
import tarfile
import time

from nacl.exceptions import CryptoError
from nacl.secret import SecretBox

MAGIC = b"PHBV1"
VERSION = 1
HOME = os.path.expanduser(os.environ.get("PHB_HOME", "~/.phb"))


def _keyfile() -> str:
    return os.path.join(HOME, "keys", "vault.key")


def passphrase() -> bytes:
    env = os.environ.get("PHB_VAULT_PASSPHRASE")
    if env:
        return env.encode("utf-8")
    keyfile = _keyfile()
    if os.path.exists(keyfile):
        with open(keyfile, "rb") as fh:
            return fh.read().strip()
    os.makedirs(os.path.dirname(keyfile), exist_ok=True)
    key = base64.b64encode(os.urandom(32))
    fd = os.open(keyfile, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as fh:
        fh.write(key)
    return key


def _derive(phrase: bytes, salt: bytes) -> bytes:
    return hashlib.scrypt(phrase, salt=salt, n=2 ** 14, r=8, p=1, dklen=32)


def encrypt_bytes(data: bytes, phrase: bytes | None = None) -> bytes:
    phrase = phrase or passphrase()
    salt = os.urandom(16)
    nonce = os.urandom(24)
    ciphertext = SecretBox(_derive(phrase, salt)).encrypt(data, nonce).ciphertext
    return MAGIC + bytes([VERSION]) + salt + nonce + ciphertext


def decrypt_bytes(blob: bytes, phrase: bytes | None = None) -> bytes:
    if not blob.startswith(MAGIC) or len(blob) < len(MAGIC) + 1 + 16 + 24:
        raise ValueError("not a PHB vault file")
    version = blob[len(MAGIC)]
    if version != VERSION:
        raise ValueError(f"unsupported vault version {version}")
    start = len(MAGIC) + 1
    salt, nonce, ciphertext = blob[start:start + 16], blob[start + 16:start + 40], blob[start + 40:]
    phrase = phrase or passphrase()
    try:
        return SecretBox(_derive(phrase, salt)).decrypt(ciphertext, nonce)
    except CryptoError as exc:
        raise ValueError("vault decryption failed (wrong key or corrupt file)") from exc


def pack(paths: list[str]) -> bytes:
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as tar:
        for path in paths:
            if os.path.exists(path):
                tar.add(path, arcname=os.path.basename(path.rstrip("/")))
    return buffer.getvalue()


def create_backup(out_path: str, paths: list[str] | None = None,
                  phrase: bytes | None = None) -> str:
    paths = paths or [os.path.join(HOME, "state"), os.path.join(HOME, "keys")]
    blob = encrypt_bytes(pack(paths), phrase)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)) or ".", exist_ok=True)
    with open(out_path, "wb") as fh:
        fh.write(blob)
    return out_path


def _safe_extract(tar: tarfile.TarFile, dest: str) -> None:
    dest_abs = os.path.abspath(dest)
    for member in tar.getmembers():
        target = os.path.abspath(os.path.join(dest_abs, member.name))
        if target != dest_abs and not target.startswith(dest_abs + os.sep):
            raise ValueError(f"unsafe path in archive: {member.name}")
    try:
        tar.extractall(dest_abs, filter="data")
    except TypeError:
        tar.extractall(dest_abs)


def restore_backup(in_path: str, dest: str = ".", phrase: bytes | None = None) -> str:
    with open(in_path, "rb") as fh:
        data = decrypt_bytes(fh.read(), phrase)
    os.makedirs(dest, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        _safe_extract(tar, dest)
    return dest


def main(argv=None):
    argv = argv or sys.argv
    cmd = argv[1] if len(argv) > 1 else "help"
    if cmd == "create":
        out = argv[2] if len(argv) > 2 else os.path.join(HOME, "vault", f"phb_{int(time.time())}.pmlq")
        print(create_backup(out, argv[3:] or None))
    elif cmd == "restore" and len(argv) > 2:
        print(restore_backup(argv[2], argv[3] if len(argv) > 3 else "."))
    else:
        print("usage: python -m phbsec.vault create [out] [paths...] | restore <file> [dest]")


if __name__ == "__main__":
    main()

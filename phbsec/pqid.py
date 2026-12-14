"""Post-quantum identity.

Generates a Dilithium (ML-DSA) keypair through liboqs when available and falls
back to Ed25519 via PyNaCl otherwise, so a node always has a usable identity.
"""

from __future__ import annotations

import os


def generate(algorithm: str | None = None) -> dict:
    algorithm = algorithm or os.environ.get("PHB_PQ_ALGO", "Dilithium3")
    try:
        import oqs

        signer = oqs.Signature(algorithm)
        public = signer.generate_keypair()
        return {
            "algo": algorithm,
            "public": bytes(public).hex(),
            "secret": bytes(signer.export_secret_key()).hex(),
            "pq": True,
        }
    except Exception:
        from nacl.signing import SigningKey

        signing_key = SigningKey.generate()
        return {
            "algo": "ed25519",
            "public": bytes(signing_key.verify_key).hex(),
            "secret": bytes(signing_key).hex(),
            "pq": False,
        }


def sign(identity: dict, message: bytes) -> str:
    if identity.get("pq"):
        import oqs

        signer = oqs.Signature(identity["algo"], bytes.fromhex(identity["secret"]))
        return signer.sign(message).hex()
    from nacl.signing import SigningKey

    return SigningKey(bytes.fromhex(identity["secret"])).sign(message).signature.hex()


def verify(identity: dict, message: bytes, signature_hex: str) -> bool:
    try:
        if identity.get("pq"):
            import oqs

            verifier = oqs.Signature(identity["algo"])
            return verifier.verify(message, bytes.fromhex(signature_hex), bytes.fromhex(identity["public"]))
        from nacl.signing import VerifyKey

        VerifyKey(bytes.fromhex(identity["public"])).verify(message, bytes.fromhex(signature_hex))
        return True
    except Exception:
        return False

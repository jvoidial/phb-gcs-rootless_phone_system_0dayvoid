import io
import os
import tarfile
import tempfile
import unittest

from phbsec import irondome, pqid, vault


class IronDomeTests(unittest.TestCase):
    def setUp(self):
        fd, self.path = tempfile.mkstemp(suffix=".txt")
        os.close(fd)
        os.environ["PHB_BLOCKLIST"] = self.path
        irondome._hits.clear()

    def tearDown(self):
        os.unlink(self.path)
        os.environ.pop("PHB_BLOCKLIST", None)

    def test_block_and_detect(self):
        self.assertTrue(irondome.block_ip("203.0.113.9"))
        self.assertTrue(irondome.is_blocked("203.0.113.9"))
        self.assertFalse(irondome.is_blocked("203.0.113.10"))

    def test_cidr_block(self):
        irondome.block_ip("198.51.100.0/24")
        self.assertTrue(irondome.is_blocked("198.51.100.42"))

    def test_unblock(self):
        irondome.block_ip("192.0.2.1")
        self.assertTrue(irondome.unblock_ip("192.0.2.1"))
        self.assertFalse(irondome.is_blocked("192.0.2.1"))

    def test_rate_limit(self):
        old_limit, old_window = irondome.RATE_LIMIT, irondome.RATE_WINDOW
        irondome.RATE_LIMIT, irondome.RATE_WINDOW = 2, 60
        try:
            self.assertFalse(irondome.rate_limited("10.0.0.1"))
            self.assertFalse(irondome.rate_limited("10.0.0.1"))
            self.assertTrue(irondome.rate_limited("10.0.0.1"))
        finally:
            irondome.RATE_LIMIT, irondome.RATE_WINDOW = old_limit, old_window


class VaultTests(unittest.TestCase):
    def test_roundtrip(self):
        blob = vault.encrypt_bytes(b"secret node state", phrase=b"passphrase")
        self.assertEqual(vault.decrypt_bytes(blob, phrase=b"passphrase"), b"secret node state")

    def test_wrong_passphrase_fails(self):
        blob = vault.encrypt_bytes(b"data", phrase=b"right")
        with self.assertRaises(ValueError):
            vault.decrypt_bytes(blob, phrase=b"wrong")

    def test_tamper_fails(self):
        blob = bytearray(vault.encrypt_bytes(b"data", phrase=b"k"))
        blob[-1] ^= 0xFF
        with self.assertRaises(ValueError):
            vault.decrypt_bytes(bytes(blob), phrase=b"k")

    def test_backup_restore(self):
        with tempfile.TemporaryDirectory() as src, tempfile.TemporaryDirectory() as dst:
            with open(os.path.join(src, "network_state.json"), "w") as fh:
                fh.write('{"ok": true}')
            archive = os.path.join(dst, "backup.pmlq")
            vault.create_backup(archive, [src], phrase=b"k")
            out = os.path.join(dst, "restored")
            vault.restore_backup(archive, out, phrase=b"k")
            self.assertTrue(os.path.exists(os.path.join(out, os.path.basename(src), "network_state.json")))

    def test_rejects_path_traversal(self):
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz") as tar:
            info = tarfile.TarInfo("../evil.txt")
            info.size = 1
            tar.addfile(info, io.BytesIO(b"x"))
        blob = vault.encrypt_bytes(buf.getvalue(), phrase=b"k")
        with tempfile.TemporaryDirectory() as d:
            archive = os.path.join(d, "evil.pmlq")
            with open(archive, "wb") as fh:
                fh.write(blob)
            with self.assertRaises(ValueError):
                vault.restore_backup(archive, os.path.join(d, "out"), phrase=b"k")


class ProxyTests(unittest.TestCase):
    class _Req:
        def __init__(self, host, headers):
            self.client = type("C", (), {"host": host})
            self.headers = headers

    def tearDown(self):
        os.environ.pop("PHB_TRUST_PROXY", None)
        os.environ.pop("PHB_TRUSTED_PROXIES", None)

    def test_ignores_forwarded_for_by_default(self):
        req = self._Req("127.0.0.1", {"x-forwarded-for": "8.8.8.8"})
        self.assertEqual(irondome.client_ip(req), "127.0.0.1")

    def test_honors_forwarded_for_from_trusted_proxy(self):
        os.environ["PHB_TRUST_PROXY"] = "1"
        req = self._Req("127.0.0.1", {"x-forwarded-for": "8.8.8.8, 10.0.0.1"})
        self.assertEqual(irondome.client_ip(req), "8.8.8.8")

    def test_ignores_forwarded_for_from_untrusted_peer(self):
        os.environ["PHB_TRUST_PROXY"] = "1"
        req = self._Req("203.0.113.5", {"x-forwarded-for": "8.8.8.8"})
        self.assertEqual(irondome.client_ip(req), "203.0.113.5")


class IdentityTests(unittest.TestCase):
    def test_sign_and_verify(self):
        identity = pqid.generate()
        message = b"envelope-bytes"
        signature = pqid.sign(identity, message)
        self.assertTrue(pqid.verify(identity, message, signature))
        self.assertFalse(pqid.verify(identity, b"other", signature))


if __name__ == "__main__":
    unittest.main()

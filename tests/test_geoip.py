import os
import tempfile
import unittest

from phbsec import geoip


class GeoBlockTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        os.environ["PHB_GEOIP_DIR"] = self.dir
        os.environ["PHB_GEO_BLOCK"] = "1"
        os.environ["PHB_GEO_BLOCK_COUNTRIES"] = "RU,IR"
        geoip.clear_cache()

    def tearDown(self):
        for key in ("PHB_GEOIP_DIR", "PHB_GEO_BLOCK", "PHB_GEO_BLOCK_COUNTRIES"):
            os.environ.pop(key, None)
        geoip.clear_cache()

    def _write(self, cc, *cidrs):
        with open(os.path.join(self.dir, f"{cc}.txt"), "w") as fh:
            fh.write("\n".join(cidrs) + "\n")

    def test_blocks_configured_country(self):
        self._write("ru", "203.0.113.0/24")
        self.assertTrue(geoip.is_geo_blocked("203.0.113.7"))

    def test_allows_unlisted_address(self):
        self._write("ru", "203.0.113.0/24")
        self.assertFalse(geoip.is_geo_blocked("198.51.100.7"))

    def test_disabled_by_default(self):
        self._write("ru", "203.0.113.0/24")
        os.environ.pop("PHB_GEO_BLOCK", None)
        self.assertFalse(geoip.is_geo_blocked("203.0.113.7"))

    def test_invalid_ip_is_not_blocked(self):
        self.assertFalse(geoip.is_geo_blocked("not-an-ip"))


if __name__ == "__main__":
    unittest.main()

import os
import unittest

from phbsec import capabilities


class CapabilityTests(unittest.TestCase):
    def tearDown(self):
        os.environ.pop("PHB_IOS", None)
        os.environ.pop("PHB_ROOT", None)

    def test_shape(self):
        c = capabilities.capabilities()
        for key in ("platform", "privilege", "root", "node", "client", "features", "notes"):
            self.assertIn(key, c)
        self.assertIn(c["privilege"], ("user", "admin"))
        self.assertTrue(c["client"])

    def test_ios_is_client_only(self):
        os.environ["PHB_IOS"] = "1"
        c = capabilities.capabilities()
        self.assertEqual(c["platform"], "ios")
        self.assertFalse(c["node"])
        self.assertFalse(c["features"]["background"])
        self.assertTrue(any("iOS" in n for n in c["notes"]))

    def test_root_maps_to_admin(self):
        os.environ["PHB_ROOT"] = "1"
        c = capabilities.capabilities()
        self.assertEqual(c["privilege"], "admin")
        self.assertTrue(c["root"])


if __name__ == "__main__":
    unittest.main()

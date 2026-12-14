import os
import unittest

from phbsec import environment


class EnvironmentTests(unittest.TestCase):
    def tearDown(self):
        os.environ.pop("PHB_ROOT", None)
        os.environ.pop("PHB_HOME", None)
        os.environ.pop("PHB_TERMUX", None)

    def test_report_shape(self):
        r = environment.report()
        for key in ("python", "arch", "arch_ok", "termux", "proot", "root", "mode",
                    "phb_home", "tools", "recommendations"):
            self.assertIn(key, r)
        self.assertIn(r["mode"], ("root", "rootless"))
        self.assertIsInstance(r["recommendations"], list)

    def test_arch_reported(self):
        self.assertEqual(environment.arch(), environment.arch().lower())
        self.assertTrue(environment.arch())

    def test_phb_root_override(self):
        os.environ["PHB_ROOT"] = "1"
        self.assertTrue(environment.is_root())
        self.assertEqual(environment.report()["mode"], "root")

    def test_phb_home_override(self):
        os.environ["PHB_HOME"] = "/tmp/phb-env-test"
        self.assertEqual(environment.phb_home(), "/tmp/phb-env-test")

    def test_termux_override(self):
        os.environ["PHB_TERMUX"] = "1"
        self.assertTrue(environment.in_termux())
        self.assertTrue(environment.report()["termux"])

    def test_tools_is_mapping(self):
        t = environment.tools()
        self.assertIn("python3", t)
        self.assertIsInstance(t["python3"], bool)


if __name__ == "__main__":
    unittest.main()

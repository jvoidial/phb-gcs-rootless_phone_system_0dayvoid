import unittest

from phbsec.selftest import run


class SelfTestTests(unittest.TestCase):
    def test_all_checks_pass(self):
        report = run()
        failed = [c for c in report["checks"] if not c["ok"]]
        self.assertTrue(report["ok"], failed)

    def test_covers_ru_ir_and_platforms(self):
        names = {c["check"] for c in run()["checks"]}
        self.assertTrue(any(n.startswith("geo.ru") for n in names))
        self.assertTrue(any(n.startswith("geo.ir") for n in names))
        self.assertIn("platform.android", names)
        self.assertIn("platform.ios_client", names)


if __name__ == "__main__":
    unittest.main()

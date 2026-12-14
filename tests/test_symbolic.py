import unittest

import phb_symbolic as symbolic


class SymbolicTests(unittest.TestCase):
    def test_catalog(self):
        report = symbolic.describe()
        self.assertEqual(report["protocol"], "phb-symbolic")
        self.assertIn("boundary_disclosure", report)

    def test_vortex(self):
        packet = symbolic.execute("VORTEX", {"seed": "edge"})
        self.assertTrue(packet["ok"])
        self.assertIn("anchor", packet)
        self.assertIn("voxels", packet)

    def test_geometry(self):
        result = symbolic.execute("GEOMETRY")
        self.assertGreaterEqual(result["count"], 10)

    def test_boundary_and_unknown(self):
        self.assertEqual(
            symbolic.execute("CLASSIFY", {"text": "astrology birth chart"})["label"],
            "not science",
        )
        self.assertFalse(symbolic.execute("missing")["ok"])


if __name__ == "__main__":
    unittest.main()

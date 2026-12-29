import unittest

from composition.lvii_pilot.gln import turns as t


class Turns(unittest.TestCase):
    def test_address(self):
        self.assertEqual(
            list(map(t.word, t.addresses().values())), ["000", "101", "110", "011"]
        )

    def test_ctrl(self):
        a, b = t.run()["exterior"]
        self.assertEqual((a["size"], a["cumulant"], a["fits"]), (48, "-1/144", False))
        self.assertTrue(b["fits"])

    def test_unequal(self):
        self.assertTrue(t.stats({"000": 3, "100": 1})["fits"])
        self.assertFalse(t.stats({"000": 1, "100": 3})["fits"])

    def test_trace(self):
        x = t.walsh()
        self.assertEqual(len(x["coefficients"]), 18)
        self.assertEqual(len(x["histogram"]), 6)
        self.assertEqual(t.contrast(0), 0)
        self.assertEqual([u for u in range(32) if t.contrast(u) == 18], [31])

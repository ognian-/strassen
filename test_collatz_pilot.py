"""Audit the constructive and counting parts of the Collatz proposal."""

import json
import unittest
from fractions import Fraction
from pathlib import Path

from composition import collatz_pilot as c


class CollatzPilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = c.run()

    def test_artifact(self):
        path = Path(__file__).parent / "artifacts/campaign30/collatz_pilot.json"
        self.assertEqual(
            json.loads(json.dumps(self.report)), json.loads(path.read_text())
        )

    def test_lift_at_threshold(self):
        for r in range(4):
            for leaf in range(3, 6 * 3**r, 6):
                for k in (2, 3, 7, 18):
                    for u in (1, 5, 7, 11, 13, 17, 101):
                        for extra in (1, 2, 17):
                            s = c.height(k, r) + extra
                            n, w = c.construct(u, k, s, r, leaf)
                            self.assertEqual(n % (6 * 3**r), leaf)
                            self.assertEqual(n, c.inverse(w, u))
                            self.assertLess(
                                (u << s) - n * 3**k,
                                Fraction(16, 13) * 2 ** c.height(k, r),
                            )

    def test_interval(self):
        for K in (2, 5, 8, 20, 64):
            for u in (1, 5, 103):
                for r in (0, 1, 2):
                    for p in (16, 17, 23, 29, 31, 32):
                        R = (u << (3 * K + 18 * 3**r - 7)) * p // 16
                        leaf = 6 * 3**r - 3
                        n, w = c.near(u, R, K, r, leaf)
                        self.assertEqual(c.inverse(w, u), n)
                        self.assertEqual(n % (6 * 3**r), leaf)
                        self.assertLess(n, R)
                        self.assertGreater(n, c.interval_ratio(K) * R)
        self.assertGreater(c.interval_ratio(20), Fraction(949, 1000))
        self.assertGreater(c.interval_ratio(200), Fraction(99, 100))

    def test_languages(self):
        for k, r in enumerate(self.report["owners"], 1):
            self.assertEqual(r["classes"], 2 * 3**k)
            self.assertEqual(r["words"], r["classes"] * r["words_per_class"])
        self.assertEqual(self.report["inverse"], (195250, 481))
        # Equal (k,S), different owners. The common last exponent reaches 1.
        self.assertEqual(c.inverse((1, 2, 8), 1), 75)
        self.assertIsNone(c.inverse((2, 1, 8), 1))
        self.assertIsNone(c.inverse((1, 2, 34), 1))
        self.assertEqual(c.inverse((2, 1, 34), 1), 5090331609)

    def test_endpoint_paths(self):
        a, b = self.report["joins"][::4]
        self.assertEqual(a["by_limit"], [28, 51, 143, 358, 613, 845, 1015, 1024])
        self.assertEqual(a["first"], dict(left=348, right=348, tie=328))
        self.assertEqual(a["worst"][:5], (75, 2457, 2463, 2469, 5))
        self.assertEqual(b["worst"][:5], (92, 10611, 10617, 10623, 5))
        self.assertTrue(c.gaps(0, 3, 1, cap=0)["unresolved"])

    def test_linear_clock(self):
        for row in self.report["affordable"]:
            k = row["depth"]
            self.assertEqual(
                row["identity"] + row["expensive_prefix"], row["within_clock"]
            )
            self.assertLessEqual(row["ordinary_max"], 16 * k + 3)
            self.assertLess(row["leaf_max"], 6 * 9**k)
            self.assertGreaterEqual((2 * k + 4) * row["same_cost"], row["identity"])
        self.assertEqual(self.report["affordable"][-1]["identity"], 32956)

    def test_fallback_law(self):
        from collections import Counter
        from math import comb

        for k in range(2, 9):
            hist = Counter()
            for v in range(1, 3**k):
                if v % 3 == 0:
                    continue
                count = 0
                for _ in range(k - 1):
                    a = 1 if v % 3 == 2 else 2
                    v = ((v << a) - 1) // 3
                    if v % 3 == 0:
                        v = 4 * v + 1
                        count += 1
                hist[count] += 1
            self.assertEqual(
                hist, {i: 2 * comb(k - 1, i) * 2 ** (k - 1 - i) for i in range(k)}
            )

    def test_two_signs(self):
        a, b = [r for r in self.report["ranks"] if r["t"] == 4 and r["h"] == 128]
        self.assertEqual(a["sizes"], [78, 74, 72])
        self.assertEqual(b["sizes"], [27, 25, 0])
        self.assertEqual(a["ranks"], [720, 780])
        self.assertEqual(b["ranks"], [6480, 5805])
        self.assertEqual([x for x, _ in a["cyclic"]], [3844, 1287, 427, 142])
        self.assertEqual([x for x, _ in b["cyclic"]], [449, 159, 55, 12])

from unittest import TestCase

from composition.fortyseven.common import past


class Laws(TestCase):
    def test_rights(self):
        D = past(59, "carriers")["guard"]
        self.assertEqual(len(D["past"]), 16)
        for f, old, new, both, killed in D["tests"]:
            self.assertLessEqual(both, 2 * old)
            self.assertGreaterEqual(both, new - 1 + killed)
        for n, t, a, b in D["ends"]:
            self.assertEqual(a, b)
            self.assertEqual(a, 2 ** (n - 3))
            self.assertGreaterEqual(t, a)

    def test_asymptotes(self):
        for rec in past(59, "carriers")["density"]:
            t, u, h, m = rec["charges"]
            a, b = 9 * min(t, u), 9 * u
            for z, err, F in rec["laws"]:
                for n, row in F:
                    self.assertEqual(row[0], 0)
                    self.assertEqual(row, sorted(row))
                    for l, p in enumerate(row):
                        H, G = (1 - z) * h, z * h
                        bill = min(
                            (9 * m + a) * l,
                            H * n + (a + b + G) * l,
                            (H + b + G // 2) * n,
                        )
                        self.assertEqual(
                            p,
                            min(
                                (9 * m + a) * l,
                                H * (n - 1) + (a + b + G) * l,
                                (H + b) * n + G * ((n + 1) // 2),
                            ),
                        )
                        self.assertLessEqual(err[0], p - bill)
                        self.assertGreaterEqual(err[1], p - bill)

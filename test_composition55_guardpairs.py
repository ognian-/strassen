"""One-edit score envelope, interruption and stopping-time accounting."""

import unittest
from itertools import product

from composition.fiftyfive._guard import certificate, retain, service
from composition.fortyseven.common import past


class TestPair(unittest.TestCase):
    def test_envelope(self):
        for delta in product(range(-1, 2), repeat=7):
            a = [9]
            for x in delta:
                a.append(a[-1] + x)
            top = sorted(range(8), key=lambda i: (-a[i], i))[:2]
            for block in (0, 1):
                ans = certificate(bytes(a), block)
                exact = valid = True
                for i in range(0 if block else 1, 8):
                    for step in (-2, -1, 1, 2):
                        v = a.copy()
                        v[i] += step
                        if any(
                            abs(v[j] - v[j - 1]) > 1 for j in (i, i + 1) if 0 < j < 8
                        ):
                            continue
                        new = sorted(range(8), key=lambda j: (-v[j], j))[:2]
                        valid &= sorted(top) == sorted(new)
                        exact &= i not in top
                self.assertEqual(ans is not None, valid)
                if valid:
                    self.assertEqual(ans[0] > ans[1], exact)

    def test_reports(self):
        z = past(55, "guardpairs")
        for family in ("old", "fresh"):
            for _, _, renew, cuts in z[family]:
                for _, a, mode, high, R in renew:
                    p, w, q, v = R[:4]
                    self.assertLessEqual(high, a)
                    self.assertEqual(48 * 121 * 144 + p + w + q - v, R[-1])
                    self.assertLessEqual(R[-1], (48 * 121 + a) * 144)
                    if mode == "global":
                        self.assertEqual(R[4], 0)
                        self.assertEqual(R[8], 0)
                for a, high, total, row in cuts:
                    self.assertLessEqual(high, a)
                    if a == 48:
                        self.assertEqual(total, list(map(sum, zip(*row, strict=True))))
                        self.assertEqual(row[-1][-1], row[-1][0])

    def test_hidden_and_hold(self):
        z = past(55, "guardproof")
        self.assertEqual(list(map(len, z["terms"])), [6, 11, 6])
        _, _, _, before, after, *_ = z["hidden"]
        V = bytes.fromhex(before)
        U = bytes.fromhex(after)
        old = sorted(range(48), key=lambda i: (-V[i], i))[:2]
        new = sorted(range(48), key=lambda i: (-U[i], i))[:2]
        self.assertTrue(all(V[i] == U[i] for i in old))
        self.assertNotEqual(old, new)
        _, _, record, *_ = z["tight"]
        val = tuple(map(tuple, record))
        paid, ticket = retain(4, 1, "guard", (), val)
        self.assertEqual(paid, 1)
        self.assertEqual(service(3, ticket, 1, 2, V)[:3], (2, 1, 0))
        self.assertEqual(service(3, ticket, 2, 2, V)[:3], (2, 0, 0))

"""Independent iteration on tiny meshes and direct endpoint checks."""

import json
from fractions import Fraction as Q
from pathlib import Path
from unittest import TestCase

from composition.fiftysix.seam import UNIT, pressure

R = json.loads((Path(__file__).parent / "artifacts/campaign56/seam.json").read_text())


def naive(C, ordinary, up, N, m):
    v = {(x, t): 10**10 for x in range(N, C * N + 1) for t in range(int(ordinary) + 1)}
    for k in range(m + 1):
        a = {}
        for x, t in v:
            if t:
                a[x, t] = 4 * v[x, 0]
            else:
                q, r = divmod(2 * x + N, 3)
                a[x, t] = (
                    v.get((2 * x, 0), 0) + 9 * v[q + int(up and r > 0), int(ordinary)]
                )
        if k == m:
            x = [Q(a[i], 4 * v[i]) * UNIT for i in v]
            return [int(min(x)), int(-(-max(x) // 1))]
        v = {i: y * 10**5 // (max(a.values()) // 10**5) for i, y in a.items()}


class TestSeam(TestCase):
    def test_exact_operator(self):
        for ordinary in (False, True):
            for up in (False, True):
                self.assertEqual(
                    pressure(5, ordinary, up, N=7, rounds=20),
                    naive(5, ordinary, up, 7, 20),
                )

    def test_clipping(self):
        for row in R["clipped"]:
            keep = []
            omit = []
            for n in range(row["start"], row["start"] + 85):
                h = n
                bits = []
                for _ in range(8):
                    bits.append(h % 2)
                    h = (3 * h + 1) // 2 if h % 2 else h // 2
                q = Q(1)
                worst = 1
                while bits:
                    b = bits.pop()
                    q = (2 * q + b) / (1 + 2 * b)
                    worst = max(worst, q)
                if worst > row["cap"]:
                    omit.append(n)
                else:
                    keep.append(n)
            self.assertEqual(row["excluded"], omit)
            self.assertEqual(row["count"], len(keep))
            for s, (mass, data) in zip((6, 8), row["linear"]):
                val = Q(mass, len(keep) * s**8)
                self.assertEqual(data["guard"][0], int(val * 10**9))

    def test_pressures(self):
        for x, y in zip(R["pressure"][::2], R["pressure"][1::2]):
            self.assertLess(x[-1][-1], y[-2][0])

import json
from collections import Counter
from unittest import TestCase

import numpy as np
import sympy as sp

from composition.campaign54 import ARCHIVE
from composition.fiftyfour import areas, readings, spares


def ball(n, r):
    if n == 0:
        yield ()
    else:
        for i in range(-r, r + 1):
            for v in ball(n - 1, r - abs(i)):
                yield (i, *v)


class Carriers(TestCase):
    def test_projectors(self):
        for m in range(2, 7):
            a = areas.audit(m)
            self.assertEqual(a["by_degree"][0], [1, 0])
            self.assertEqual(a["by_degree"][-1], [0, 0])
        self.assertEqual(areas.audit(4)["by_degree"][2], [2, 5, 0, 2, 1])
        self.assertEqual(areas.audit(12)["by_degree"][5], [297, 791, 132, 165, 3])

    def test_signed_confluent(self):
        a = readings.sparse()
        self.assertEqual(
            a["confluent"]["monic_low_first"],
            ["0", "-500", "-200", "115", "19", "-11", "1"],
        )
        self.assertEqual(a["reciprocal"]["coefficients"], ["1", "-4", "9", "-3"])
        self.assertEqual(a["collision"]["coefficients"], ["5", "-2"])
        self.assertEqual(readings.motions([4, 3, 2, 1])["power_det"], 10368)
        self.assertEqual(readings.folding()["sum_rank"], 7)
        self.assertEqual(readings.reciprocal()["input_index"], [1, 2, 8, 48, 384])

    def test_integer_misses(self):
        a = spares.pascal(45, 37)
        for e, q in [((2, 37), 1), ((7, 42), 1), ((7, 43), 3), ((8,), 37)]:
            v = readings.smith(a[[j for j in range(45) if j not in e], :])
            self.assertEqual(v[-1], q)

    def test_linear_rows(self):
        c = json.loads((ARCHIVE / "spares.json").read_text())["hybrid"]
        H = np.array(c["columns"])
        s = json.loads((ARCHIVE / "restore.json").read_text())
        i, j, k, r, want = s["first"]
        found = {}
        ways = Counter()
        for v in ball(8, 4):
            z = H @ v
            if (z[[i, j, k]] == np.eye(3, dtype=int)[:, r]).all():
                n = sum(map(abs, v))
                ways[n] += 1
                found[n] = min(found.get(n, 10000000), abs(z).sum() - 1)
        self.assertEqual(
            [[k, ways[k], found[k]] for k in sorted(found)], [w[:3] for w in want]
        )
        self.assertEqual(
            s["worst"], {"norm": 76, "raw_at_norm": 12425, "raw": 10040, "gap": 4254}
        )
        for _, (i, j, k, r, C) in s["records"].values():
            for n, _, a, *x in C:
                self.assertEqual(sum(map(abs, x)), n)
                self.assertEqual(a, abs(H @ x).sum() - 1)
                self.assertEqual(
                    list(H[[i, j, k]] @ x), list(np.eye(3, dtype=int)[:, r])
                )
                self.assertGreaterEqual(a + 1, 95 * n)
        h = sp.Matrix(H.T)
        e = c["four"]
        self.assertEqual(readings.smith(h[:, e])[-1] % 2, 0)
        self.assertEqual(readings.smith(h[:, e[:-1]]), [1] * 3)

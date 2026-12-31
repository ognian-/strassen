"""Independent Taylor test of activity fibres and physical costs."""

import json
import unittest
from itertools import product
from pathlib import Path

import sympy as sp

from composition.sixty import rings


def taylor(edges, a):
    lcms = [0]
    for e in edges:
        lcms += [t | e for t in lcms]
    n = len(lcms)
    mats = [sp.zeros(n, n) for _ in range(len(edges) + 2)]
    for j in range(1, n):
        for k, pos in enumerate(rings.bits(j)):
            if (lcms[j] & ~lcms[j ^ pos]) & ~a == 0:
                mats[j.bit_count()][j ^ pos, j] = (-1) ** k
    ranks = [m.rank() for m in mats]
    return tuple(
        int(sp.binomial(len(edges), i)) - ranks[i] - ranks[i + 1]
        for i in range(len(edges) + 1)
    )


class Rings(unittest.TestCase):
    def test_taylor(self):
        for n, e in [
            (4, (3, 6, 12)),
            (4, (3, 13)),
            (5, (7, 11, 21)),
            (5, (3, 5, 9, 22)),
        ]:
            for a in range(1 << n):
                b = rings.at(n, e, a)
                self.assertEqual(taylor(e, a) + (0,) * (n - len(e)), b)

    def test_hidden(self):
        src = Path(__file__).parent / "artifacts/campaign60/rings.json"
        data = json.loads(src.read_text())
        t = data["catalogue"]
        self.assertEqual(t["prices"], [[1, 5724], [2, 1170]])
        self.assertEqual(sum(r[1] for r in t["misses"]), 140)
        for e, _, _, plain, full, _, (witness, d) in t["misses"]:
            self.assertFalse(plain)
            self.assertTrue(full)
            self.assertEqual(
                sum(
                    (-1) ** x.bit_count()
                    for x in range(32)
                    if all(any(y & x & k == y for y in e) for k in witness)
                ),
                d,
            )
        self.assertEqual(data["germ"]["top"], [[-1, -4, -6, -4, -1], [1, 2, 1, 0, 0]])

    def test_path_circuit(self):
        for a, b, c, d in product([0, 1], repeat=4):
            u, v = b * (a + c - a * c), c * d
            self.assertEqual(u * v, b * c * d)
            self.assertEqual(rings.path(a + 2 * b + 4 * c + 8 * d), u + v - u * v)

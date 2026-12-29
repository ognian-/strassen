import json
import unittest
from collections import Counter
from fractions import Fraction
from itertools import permutations, product
from pathlib import Path

from composition.fiftyseven import freeprice as f
from composition.fortyseven.common import past


class CyclicPrice(unittest.TestCase):
    def test_population(self):
        D = past(57, "freeprice")
        self.assertEqual(D["minimum"], 110)
        self.assertEqual(len(D["profiles"]), 468)
        full = Counter()
        for key in D["profiles"]:
            w, m = key.split(".")
            z = tuple(map(int, w))
            thin = list(f.t.bits(int(m)))
            self.assertTrue(all(j + 1 in z for j in thin))
            orbit = set()
            for a, s, h in product(range(6), (-1, 1), permutations((1, 2, 3))):
                p = (0, *h)
                v = tuple(p[z[(a + s * k) % 6]] for k in range(6))
                t = sum(1 << (h[j] - 1) for j in thin)
                orbit.add((v, t))
            full.update(orbit)
        expected = {
            (w, m)
            for w in product(range(4), repeat=6)
            for m in range(8)
            if all(i + 1 in w for i in f.t.bits(m))
        }
        self.assertEqual(full, Counter(expected))

    def test_exception(self):
        G, D = past(57, "coregraph")
        self.assertEqual(
            (len(D["details"]), sum(q[1] for q in D["details"])), (96, 1083)
        )
        miss = [
            (i, j)
            for i, (a, b) in enumerate(zip(G["graph"], D["graph"], strict=True))
            if i % 36 == 0
            for j in f.t.bits(a & ~b)
        ]
        self.assertEqual(len(miss), 174)
        self.assertTrue(all(16 <= j % 36 < 25 for i, j in miss))
        images = f.c.transport()[1]
        f.geometry(D["graph"], images)
        self.assertEqual(D["edges"], 5358)
        self.assertGreater(min(d.bit_count() for d in D["graph"]), 1)
        H = f.c.demands(D["details"], images)
        z = (1, 1, 2, 2, 3, 3)
        mask = 1
        args = (z, D["graph"], H, dict(f.patterns(z, images))[mask], (0,))
        q = json.loads(Path(f.__file__).with_name("_cyclicprices.json").read_text())[
            "112233.1"
        ]
        archive = past(57, "freeprice")["profiles"]
        self.assertEqual(f.tree(*args, *q), archive["112233.1"])
        rows = [r for v in archive.values() for r in v]
        self.assertEqual(
            (len(rows), sum(r[1] for r in rows), sum(r[2] for r in rows)),
            (514, 455, 256175),
        )
        self.assertTrue(all(Fraction(s) > 109 for _, _, n, s in rows if n))
        with self.assertRaises(AssertionError):
            f.tree(*args, [], [[[0, 1, 2]], []])

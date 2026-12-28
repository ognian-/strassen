"""Sharp count conditioning and signed floor enclosures."""

import json
import unittest
from itertools import product
from pathlib import Path
from random import Random

from composition.fiftysix import coupledrows as c


class Checks(unittest.TestCase):
    def test_support(self):
        z = [-8, 20, -7, 11, 0, 1, 1]
        A = c.support(z)
        ranges = {}
        for word in product((-1, 0, 1), repeat=len(z)):
            counts = (sum(word[1::2]), sum(word[::2]))
            ranges.setdefault(counts, []).append(
                sum(v * t for v, t in zip(word, z, strict=True))
            )
        for (x, y), values in ranges.items():
            a, b = min(values), max(values)
            self.assertTrue(c.keep(a, A, x, y, 0))
            self.assertTrue(c.keep(b, A, x, y, 0))
            self.assertFalse(c.keep(a - 1, A, x, y, 0))
            self.assertFalse(c.keep(b + 1, A, x, y, 0))

    def test_signed(self):
        g = Random(565654)
        for i in (89, 160, 209, 224):
            shifts, *planes = c.native.vectors(i)
            R = [v[3::-1] for v in c.geometry.V[1 : i + 1]]
            word = [g.choice((-1, 0, 1)) for _ in range(i)]
            z = [c.dot(col, word) for col in zip(*R, strict=True)]
            U = [v >> t for v, t in zip(z, shifts, strict=True)]
            M = [[v >> t for v, t in zip(row, shifts, strict=True)] for row in R]
            for a in planes:
                H = c.support([c.dot(row, a) for row in M])
                eps = (i + 1) * sum(map(abs, a))
                self.assertTrue(
                    c.keep(c.dot(U, a), H, sum(word[1::2]), sum(word[::2]), eps)
                )

    def test_faces(self):
        rows = json.loads(Path("artifacts/campaign56/coupledrows.json").read_text())[
            "rows"
        ]
        gain = 0
        for m, n, (a, b, aa, bb), (track, first) in rows:
            self.assertEqual((a, b), (aa, bb))
            gain += a[-1] - b[-1]
            word, J, hit, bound = first
            self.assertGreater(hit, bound)
            self.assertLess(track[-1], n)
            h = c.geometry.minors(J)
            v = c.dot(c.geometry.V[m], h)
            for i, z in enumerate(word, 1):
                v += (1 if z == "+" else -1 if z == "-" else 0) * c.dot(
                    c.geometry.V[m - i], h
                )
            self.assertEqual(abs(v), hit)
            self.assertEqual(
                sum(abs(c.dot(t, h)) for t in c.geometry.V[1 : m - 14]), bound
            )
        self.assertEqual(gain, 51)


if __name__ == "__main__":
    unittest.main()

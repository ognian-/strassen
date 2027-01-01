"""Independent spot checks for the two degree-eighteen readings."""

import json
import unittest
from itertools import combinations, permutations
from pathlib import Path

from composition.lxii_hodge.verify import EXC, U, parts

HERE = Path(__file__).parent / "artifacts" / "campaign63"


class Product(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((HERE / "product.json").read_text())
        cls.labels = sorted(w for s in EXC for w in permutations(s))

    def test_conjugate_line(self):
        z = (20, 31, 1, 20, 25, 22)
        labels = [
            v for v in self.labels if all(i <= j for i, j in zip(v, z, strict=True))
        ]
        self.assertEqual(labels, [(4, 31, 1, 16, 25, 22), (16, 31, 1, 4, 25, 22)])
        a = self.data["marked"]
        self.assertEqual(tuple(28 * j % 33 for j in a), labels[0])
        self.assertEqual([j for j in range(11) if j % 3 == 2], [2, 5, 8])
        for gamma, want in [(1, 0), (-1, 2)]:
            # Auxiliary ternary-cycle control on six nonzero scalars modulo seven.
            choices = [
                (x, y)
                for x in range(1, 7)
                for y in range(1, 7)
                if (x * y + gamma) % 7 == 0
            ]
            self.assertEqual(len(choices), 6)
            closed = []
            for x, y in choices:
                z = (x, y, y, y, y, y)
                if all((i * j + gamma) % 7 == 0 for i, j in combinations(z, 2)):
                    closed.append(z)
            self.assertEqual(len(closed), want)

    def test_partners(self):
        for z, row in self.data["two_way"]:
            self.assertEqual(len(row), 2)
            coef = {35: 2, 37: 1}[sum(z)]
            z = tuple(3 * i + coef for i in z)
            expected = []
            for v in self.labels:
                if v[0] % 3 == coef and all(i >= j for i, j in zip(z, v, strict=True)):
                    expected.append(
                        [[int((i - j) / 3) for i, j in zip(z, v, strict=True)], list(v)]
                    )
            self.assertEqual(sorted(row), sorted(expected))

    def test_mask_and_product(self):
        for i, row in enumerate(self.data["no_aligned_51"], 1):
            # Undo normalization by an orbit. Fix the axis set to the first i slots.
            self.assertEqual(
                (462 - 5 * i) * (24 * i), row[0] * 144 // (6, 15, 20, 15, 6, 1)[i - 1]
            )
            self.assertFalse(row[-1])
        for _, seq in self.data["aligned_51"]:
            self.assertEqual(seq[-1], [285, 144])
        v = tuple(self.data["marked"])
        for t in U:
            w = tuple(t * i % 33 for i in v)
            self.assertTrue(all(i % 11 for i in w[:-1]))
            self.assertEqual(w[-1] % 11, 0)
            for s in U:
                other = tuple(s * i % 33 for i in v)
                if sorted(w) != sorted(other):
                    continue
                q = [w.index(j) for j in other]
                self.assertEqual(
                    sum(r > k for j, k in enumerate(q) for r in q[:j]) % 2, 0
                )

    def test_reverse_row(self):
        # Direct weak-composition convolution in the cubed variables.
        h = self.data["square"]["h"]
        self.assertEqual(sum(h), 90)
        for label, total, expected, _ in self.data["square"]["by_shape"]:
            hits = 0
            values = [0] * 6
            unweighted = 0
            for v in permutations(label):
                d = [(32 - w - i) // 3 for w, i in zip(v, h, strict=True)]
                for axis in range(6):
                    d[axis] += 11
                    if min(d) >= 0:
                        t = sum(
                            all(a <= b for a, b in zip(u, d, strict=True))
                            for u in parts(6)
                        )
                        signed = t * (-1) ** sum(
                            x < y for i, x in enumerate(v) for y in v[:i]
                        )
                        hits += t
                        unweighted += signed
                        values[axis] += signed * (33 - v[axis])
                    d[axis] -= 11
            self.assertEqual(hits, total)
            self.assertEqual(values, expected)
            self.assertEqual(unweighted, 0)


if __name__ == "__main__":
    unittest.main()

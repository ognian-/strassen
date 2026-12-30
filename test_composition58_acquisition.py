"""Direct sums over all hidden paths and over all hit/miss words."""

import unittest
from fractions import Fraction as Q
from itertools import product
from math import prod

from composition.fortyseven.common import past


def failure(word, sign, fresh):
    paths = list(product((3, 15), repeat=len(word) if fresh else 1))
    return sum(
        prod(Q(path[j if fresh else 0], 16) for j, a in enumerate(word) if a == sign)
        for path in paths
    ) / len(paths)


def probabilities(s, radii):
    a, b = (1, -1, 0, 0, 0), (0, 0, 1, -2, 1)
    layers = {(): [Q(1, 5)] * 5}
    for x in radii:
        following = {}
        for prefix, mass in layers.items():
            for bit in (0, 1):
                q = [min(1, x * j) for j in (5, 4, 3, 2, 1)]
                weight = [
                    v * (r if bit else 1 - r) for v, r in zip(mass, q, strict=True)
                ]
                following[prefix + (bit,)] = [
                    sum(
                        t * Q(4 + s * (a[i] * b[j] + b[i] * a[j]), 20)
                        for i, t in enumerate(weight)
                    )
                    for j in range(5)
                ]
        layers = following
    return {word: sum(v) for word, v in layers.items()}


class TestAcquisition(unittest.TestCase):
    def test_deadlines(self):
        for fresh, records in zip(
            [True, False], past(58, "acquisition")["success"], strict=True
        ):
            for n, b, success, w in records:

                def score(prefix, n=n, b=b, fresh=fresh):
                    return (
                        1
                        - sum(
                            failure(tuple(prefix) + (j,) * (n - b), j, fresh)
                            for j in (0, 1)
                        )
                        / 2
                    )

                self.assertEqual(score(w), Q(success))
                self.assertEqual(score(w), max(map(score, product((0, 1), repeat=b))))

    def test_words(self):
        for x in (Q(1, 8), Q(1, 5), Q(1, 4), Q(3, 10), Q(1, 3), Q(1, 2), Q(4, 5)):
            self.assertEqual(probabilities(1, [x] * 6), probabilities(-1, [x] * 6))
        result = [probabilities(s, [Q(1, 5), Q(1, 2)])[1, 1] for s in (1, -1)]
        self.assertEqual(list(map(str, result)), past(58, "acquisition")["two_radii"])
        self.assertEqual(result, [Q(539, 1000), Q(541, 1000)])

    def test_atoms(self):
        # Difference quotients from the right, including both threshold atoms.
        for s in (1, -1):
            x, y, h = Q(1, 4), Q(1, 3), Q(1, 100)

            def k(i, j, s=s, x=x, y=y, h=h):
                return probabilities(s, [x + i * h, y + j * h])[1, 1]

            joint = sum(
                (1 + x / h if i == 0 else -x / h)
                * (1 + y / h if j == 0 else -y / h)
                * k(i, j)
                for i, j in product((0, 1), repeat=2)
            )
            self.assertEqual(joint, Q(6, 25))

    def test_scale_messages(self):
        tot = [Q(0)] * 3
        for a, b, c in product([Q(3, 16), Q(15, 16)], repeat=3):
            scores = [1 - (a + b * c) / 2, 1 - (b + a * c) / 2, 1 - (c + a * b) / 2]
            j = int(a > b)
            self.assertEqual(scores[j], max(scores[:2]))
            self.assertEqual(scores[2 if a == b == Q(15, 16) else j], max(scores))
            for i in range(3):
                tot[i] += max(scores[: i + 1]) / 8
        self.assertEqual(tot, [Q(287, 512), Q(77, 128), Q(619, 1024)])

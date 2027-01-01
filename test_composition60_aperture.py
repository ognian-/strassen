"""Independent vertex counts for the measured inverse and its limits."""

import json
import unittest
from fractions import Fraction as Q
from itertools import combinations, pairwise, product

from composition.campaign60 import ARCHIVE
from composition.sixty.aperture import inverse


def survival(word, step, r):
    # Count rotations literally, including points exactly on the left endpoint.
    alive = set(range(len(word)))
    answer = []
    for i in range(r + 1):
        alive = {j for j in alive if word[(j + i * step) % len(word)]}
        answer.append(len(alive))
    return answer


def read(n, masses):
    # Sum the three commutant ranks over disjoint strata.
    return [(n - 2 * a + b) + 2 * (2 * a - 2 * b) + 8 * b for a, b in pairwise(masses)]


class Aperture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = json.loads((ARCHIVE / "aperture.json").read_text())

    def test_inverse(self):
        for n in range(1, 36):
            for q in range(n + 1):
                word = [i < q for i in range(n)]
                for step in range(1 + n // 2):
                    profile = survival(word, step, 6)
                    observed = [Q(x, n) for x in read(n, profile)]
                    self.assertEqual(inverse(observed), [Q(x, n) for x in profile])

    def test_stability(self):
        for n in range(2, 27):
            cases = [
                survival([i < q for i in range(n)], step, 3)
                for q in range(n + 1)
                for step in range(1 + n // 2)
            ]
            for large, small in combinations(cases, 2):
                delta = max(
                    abs(x - y)
                    for x, y in zip(read(n, large), read(n, small), strict=True)
                )
                for i, (p, r) in enumerate(((113, 36), (19, 18), (7, 25), (39, 125))):
                    self.assertLessEqual(r * abs(large[i] - small[i]), p * delta)

    def test_gaussian_witnesses(self):
        for key, rows in self.result["phase_box_corners"].items():
            self.assertEqual(len(rows), 4)
            for row in rows:
                a, b, e = map(Q, (row["a"], row["b"], row["e"]))
                self.assertTrue(Q(311, 1000) < a < Q(312, 1000))
                self.assertTrue(Q(484, 1000) < b < Q(485, 1000))
                s, l = [[Q(t) for t in row[p]] for p in ("17", "29")]
                self.assertEqual((s[2], l[2]), (0, e))
                diff = [x - y for x, y in zip(read(1, l), read(1, s), strict=True)]
                self.assertEqual(diff, list(map(Q, row["trace_difference"])))
                if key == "tied":
                    self.assertEqual(diff, [0, 0, 9 * e / 2])
                else:
                    self.assertEqual(36 * (l[0] - s[0]), 113 * max(map(abs, diff)))

    def test_orbits_avoiding_the_aperture(self):
        # Include every non-generating step, so an entire orbit can stay dark.
        for n in range(1, 10):
            for inactive in product((False, True), repeat=n):
                k = max(
                    1, sum(inactive[i - 1] and not x for i, x in enumerate(inactive))
                )
                for step in range(1 + n // 2):
                    labels = set()
                    for j, off in enumerate(inactive):
                        t = next(
                            (
                                r
                                for r in range(1, n + 1)
                                if not inactive[(j + r * step) % n]
                            ),
                            None,
                        )
                        if not off or t is None:
                            labels.add(t)
                    self.assertLessEqual(len(labels), 3 * k)

    def test_hidden_histories(self):
        for m in range(1, 6):
            info = self.result["runs"][str(m)]
            n = info["period"]
            laws = []
            for sign in (-1, 1):
                word = []
                for i, num in enumerate(info["multiplicities"], 1):
                    word += ([1] * i + [0]) * max(0, sign * num)
                self.assertLessEqual(len(word), n)
                word.extend([0] * (n - len(word)))
                profile = survival(word, 1, m + 1)
                laws.append(read(n, profile))
            self.assertEqual(laws[0][:m], laws[1][:m])
            self.assertNotEqual(laws[0][m], laws[1][m])

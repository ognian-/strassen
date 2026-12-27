import json
import unittest
from itertools import combinations, product
from pathlib import Path

from composition.fiftyfive import arrivalorders as A
from composition.liv_pilot.branches import image, reduce_rows


class Delayed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(
            (
                Path(__file__).parent / "artifacts/campaign55/arrivalorders.json"
            ).read_text()
        )

    def test_literal_images(self):
        for m in (3, 4, 5):
            fibers = {}
            for i in product(range(5), repeat=3):
                x = [5 * j + (i[j] if j < 3 else 0) * 125 for j in range(m)]
                y = image(5, 4, x)
                key = 0 if m < 5 else sum(i) % 5
                self.assertEqual(fibers.setdefault(key, y), y)
            self.assertEqual(len(set(fibers.values())), 1 if m < 5 else 5)

    def test_memory_by_polynomial_lists(self):
        cases = A.assignments(7)
        for n in (5, 6):

            def all_cubics(a, n=n):
                out = set()
                for w in product(range(7), repeat=4):
                    y = tuple(sum(t * x**j for j, t in enumerate(w)) % 7 for x in a)
                    if not any(y[n:]):
                        out.add(y[:n])
                return out

            base = all_cubics(cases[0])
            for i in (0, 1, 7, 9, 23, 45, 103):
                size = len(base & all_cubics(cases[i]))
                d = self.data["old_only"]["any_pair"][i][n - 5]
                self.assertEqual(size, 7 ** (n - d))

    def test_survivors_and_weights(self):
        for panel in self.data["menus"]:
            for b, cost, g, left, right in panel["orders"]:
                self.assertEqual(sum(7 - len(h) for h in g), cost)
                for rows, a in ((left, range(7)), (right, b)):
                    for r in rows:
                        for k in range(4):
                            self.assertEqual(sum(y * x**k for x, y in zip(a, r)) % 7, 0)
                    for tri in combinations(rows, 3):
                        self.assertEqual(len(reduce_rows(tri, 7)), 3)

    def test_robust_star(self):
        for centers, count, _, tests in self.data["forest"]:
            for k in range(centers):
                for i in range(count):
                    rows = {
                        tuple(
                            17 if j in g and k not in g else 16
                            for g in tests[:i] + tests[i + 1 :]
                        )
                        for j in range(6)
                        if j != k
                    }
                    self.assertEqual(len(rows), 5)

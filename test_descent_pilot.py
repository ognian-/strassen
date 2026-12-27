"""Independent observations for the mid-LIV change-of-scope proposal."""

import json
import unittest
from itertools import combinations, product
from pathlib import Path

from composition.liv_pilot.branches import profile, tree

BASE = Path(__file__).parent / "artifacts" / "campaign54_pilot"


def data():
    return json.loads((BASE / "descent.json").read_text())


class Descent(unittest.TestCase):
    def test_integers_with_carries(self):
        # The panel uses polynomial coefficients over finite fields.
        # Independently enumerate in Z/2^j with actual carries.
        for points in [(0, 2, 6), (0, 4, 8), (1, 3, 7), (0, 1, 2)]:
            parts = tree(2, 4, points)
            for m in range(1, 5):
                d = 2**m
                all_rows = set(product(range(d), repeat=3))
                full = {
                    tuple((a + b * x + c * x * x) % d for x in points)
                    for a, b, c in all_rows
                }
                pairs = {
                    r
                    for r in all_rows
                    if all(
                        (r[i] - r[j])
                        % (
                            2
                            ** sum(
                                points[i] % (2**t) == points[j] % (2**t)
                                for t in range(1, m + 1)
                            )
                        )
                        == 0
                        for i, j in combinations(range(3), 2)
                    )
                }
                self.assertLessEqual(full, pairs)
                for k, sub in enumerate((all_rows, pairs, full), 1):
                    self.assertEqual(len(sub), 2 ** profile(parts, k)[m - 1])

    def test_pairs_at_every_precision(self):
        a = data()
        self.assertEqual(
            [x["marked"][1] for x in a["diagrams"]],
            [[0], [0, 0], [0, 0, 1], [0, 0, 1, 0]],
        )
        for row in a["diagrams"]:
            self.assertEqual(row["kernels"][12], 3)
        self.assertEqual(a["pole"]["matched"], [[[1, 8, 9], [3, 3, 12]]])
        self.assertEqual(a["pole"]["squares"], [146, 162])
        self.assertEqual([r[2] for r in a["pole"]["precision"]], [5, 6])

    def test_recovery_count(self):
        a = data()["branches"]
        self.assertEqual(
            a["common"],
            {
                "classes": 30,
                "insert": [True, False],
                "tuples": 3750,
                "multiplicity": 125,
            },
        )
        self.assertEqual(
            [
                sum(p[k] for p in a["panels"])
                for k in ("tests", "tuples", "trees", "classes")
            ],
            [42813, 42774, 132, 137],
        )
        for p, n, r, images, preimages, w, steps in data()["conductor"]["groups"]:
            self.assertEqual(images * preimages, p**n)
            self.assertEqual(steps, p ** (2 * n))
            self.assertEqual(w, min((p - 1) * r, n))

    def test_elliptic_descent(self):
        a = data()
        self.assertEqual(a["square"]["smith"], [1, 2])
        self.assertEqual(a["hexagonal"]["smith"], [1, 1])
        for n, b, c in a["square"]["covers"]:
            self.assertEqual((b, c), (n if n % 2 == 0 else 0, 0))
        for n, b, c in a["hexagonal"]["covers"]:
            self.assertEqual((b, c), (n, 1))
        self.assertEqual(
            a["translations"]["O_P_R_S"],
            [[1, 1, 1, 1], [1, 1, -1, -1], [1, -1, 1, -1], [1, -1, -1, 1]],
        )
        self.assertEqual(a["translations"]["best"][-1][0], 3)

    def test_every_transcript(self):
        # Enumerate binary replies, retaining all true edges and the empty
        # graph with their exact discrepancy counts. Never call the solver.
        bases = list(combinations(range(6), 2)) + [()]
        F = data()["forest"]
        decision = {(u, v, t): set(S) for u, v, t, S in F["adaptive"]["nodes"]}
        seen = set()
        found = {}
        for bits in product([0, 1], repeat=8):
            errs = [0] * 16
            for index, bit in enumerate(bits):
                if sum(d <= 1 for d in errs) <= 1:
                    break
                key = tuple(
                    sum(1 << j for j, x in enumerate(errs) if x == d) for d in (0, 1)
                ) + (8 - index,)
                seen.add(key)
                mask = decision[key]
                for n, e in enumerate(bases):
                    errs[n] += int(bit != int(len(e) == 2 and set(e) <= mask))
            possible = [i for i, d in enumerate(errs) if d <= 1]
            self.assertLessEqual(len(possible), 1)
            if possible:
                found[bits] = possible[0]
        self.assertSetEqual(set(found.values()), set(range(16)))
        self.assertSetEqual(seen, set(decision))
        stars = [set(S) for S in F["fixed"]["panels"]]
        self.assertEqual(len(stars), 9)
        for a, b in combinations(bases, 2):
            self.assertGreaterEqual(
                sum(
                    (bool(a) and set(a) <= Q) != (bool(b) and set(b) <= Q)
                    for Q in stars
                ),
                3,
            )


if __name__ == "__main__":
    unittest.main()

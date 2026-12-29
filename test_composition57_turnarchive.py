import unittest
from fractions import Fraction as Q
from itertools import accumulate, pairwise, permutations

from composition.fortyseven.common import past


class Exterior(unittest.TestCase):
    def test_population(self):
        D = past(57, "turnarchive")
        self.assertEqual(len(D), 24)
        for k, r in enumerate((11142144, 10723732)):
            self.assertEqual(sum(row[k]["cells"] for row in D.values()), 12247552)
            self.assertEqual(sum(row[k]["canceled"] for row in D.values()), 0)
            self.assertEqual(
                [
                    sum(row[k]["by_missing"][j][1] for row in D.values())
                    for j in range(4)
                ],
                [r, 8464 * k, 0, 0],
            )

    def test_first_release(self):
        D = past(57, "freezepath")
        self.assertEqual(len(D), 8)
        for z in D.values():
            self.assertEqual(z["direct"], z["release"])
            self.assertEqual(
                sum(n for a, n in z["changes"] if a[0] == 1 and not a[1]), 720
            )
            for i, _, cov, v, terms in z["samples"]:
                self.assertEqual(sum(map(Q, terms)), Q(v))
                self.assertEqual(cov.count("0"), int(i == 0))
                self.assertNotEqual(Q(v), 0)
        q = D["2.10.original.2"]
        self.assertEqual(q["pair"], [1, 9])
        self.assertEqual(q["samples"][0][3], "-31395749/474843541925696112")

    def test_sign_cube(self):
        D = past(57, "freezepath")
        H = {}
        for key, z in D.items():
            first = z["profiles"][0][1]
            f = [int(t != first) for _, t, _ in z["profiles"]]
            self.assertTrue(all(t != 0 for _, t, _ in z["profiles"]))
            if not any(f):
                continue
            mob = sum((-1) ** i.bit_count() * a for i, a in enumerate(f))
            changes = max(
                sum(f[a] != f[b] for a, b in pairwise(w))
                for p in permutations(range(6))
                for w in [list(accumulate((1 << i for i in p), initial=0))]
            )
            H[key] = (sum(f), mob, changes)
        self.assertEqual(
            H,
            {
                "3.10.original.1": (1, 1, 2),
                "3.10.original.2": (8, 2, 4),
                "3.10.euler.2": (62, 0, 1),
                "3.11.shuffle.2": (6, 0, 4),
            },
        )

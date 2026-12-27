"""Direct physical retrieval of short contrasts and the late-bit support obstruction."""

import json
from itertools import combinations
from unittest import TestCase

from sympy import Matrix, isprime

from composition.campaign55 import ARCHIVE
from composition.fiftyfive import ulamodd as o
from composition.fiftyfive import ulamsplit as s


def orbit(t, n=10):
    return [tuple(sorted((i + j) % n for i in t)) for j in range(n)]


def values(r, j, c):
    return [(2 * r - 1) ** 2 + j + c - 1 + i * (4 * r // 5) for i in range(10)]


class Odd(TestCase):
    def test_offsets(self):
        for n in range(2, 12):

            def total(t, n=n):
                def advance(bits):
                    x = 0
                    for i in range(n):
                        x = 3 * x + 2**i if i in bits else x
                    return x

                return sum(advance(bits) for bits in orbit(t, n))

            for w in range(n + 1):
                for t in combinations(range(n), w):
                    self.assertEqual(total(t), total([-i for i in t]))

    def test_lattice(self):
        data = json.loads((ARCHIVE / "ulamodd.json").read_text())
        for m in (3, 4, 5):
            n = 2 * m
            rows = data[str(m)]
            S = list(combinations(range(n), m))
            by_orbit = [min(orbit(t, n)) for t in S]
            P = rows["odd_pairs"]
            H = Matrix(
                [
                    [int(list(t) == u) - int(list(t) == v) for u, v in P]
                    for t in by_orbit
                ]
            )
            G = Matrix(
                [
                    [
                        sum(H[j, k] for j, t in enumerate(S) if set(q) <= set(t))
                        for k in range(len(P))
                    ]
                    for q in combinations(range(n), m - 1)
                ]
            )
            self.assertEqual(len(P) - G.rank(), o.dimension(m))
            if not rows["odd_kernel"]:
                continue
            V = H * Matrix(rows["odd_kernel"]).T
            U = Matrix(
                [[int(bool(set(t) & set(v))) for t in S] for v in rows["union_menu"]]
            )
            self.assertEqual(abs((U * V).det()), 1)
            self.assertTrue((G * Matrix(rows["odd_kernel"]).T).is_zero_matrix)

    def test_three_orbits(self):
        left = [(2050, 562), (2055, 438), (2060, 1480)]
        right = [(2070, 1506), (2050, 1548), (2055, 1356)]

        def sources(x):
            return [
                q
                for r, j in x
                for q in orbit(
                    [i for i, label in enumerate(values(r, j, 1)) if isprime(label)]
                )
            ]

        A, B = map(sources, (left, right))
        self.assertEqual(len(set(A + B)), 60)
        for t in combinations(range(10), 4):
            self.assertEqual(
                sum(set(t) <= set(q) for q in A), sum(set(t) <= set(q) for q in B)
            )
        p = set(range(10)) - {0, 1, 3, 5, 7}
        self.assertEqual(sum(bool(p & set(q)) for q in A), 29)
        self.assertEqual(sum(bool(p & set(q)) for q in B), 30)

    def test_all_affine(self):
        q = 4096
        words = set()
        for u in range(1, q, 2):
            for i in range(10):
                w = sum(1 << j for j in range(10) if ((j - i) * u) % q >= q // 2)
                words.add(w)
                words.add(w ^ 1023)
        self.assertEqual(s.circle(), words)
        self.assertTrue(all(o.mask(t) not in words for t in orbit([0, 1, 2, 4, 6])))

    def test_late_labels(self):
        data = json.loads((ARCHIVE / "ulamsplit.json").read_text())
        for key, row in data.items():
            if "/" not in key:
                continue
            a, c = map(int, key.split("/"))
            for name, d in row.items():
                self.assertEqual(
                    d["rank"],
                    ([2, 3, 3] if name.startswith("digit") else [1, 4, 4])[
                        int(name[-1]) - 4
                    ],
                )
                for r, j, t in d["first_examples"].values():
                    self.assertTrue(a <= r < a + 256)
                    h = 4 * r // 5
                    k = (h & -h).bit_length() - 1 + int(name[-1])
                    seq = values(r, j, c)
                    for _ in range(k):
                        seq = [
                            (3 * x + 1) // 2
                            if x % 2 and name.startswith("shortcut")
                            else x // 2
                            for x in seq
                        ]
                    self.assertEqual(t, [i for i, x in enumerate(seq) if x % 2])

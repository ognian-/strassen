"""Independent finite torsion, linear-functional and erasure controls."""

from collections import Counter
from itertools import combinations, combinations_with_replacement, permutations, product
from unittest import TestCase

from composition.lvii_pilot.gln import real_traces as t


class TraceTest(TestCase):
    def test_duplicates(self):
        for L in combinations_with_replacement(t.GRID, 4):
            cut = min(
                n for n in range(4) if any(t.reasons(q) for q in combinations(L, 4 - n))
            )
            self.assertEqual(cut, t.price(L))
        self.assertEqual(t.reasons([(0, 0), (1, 2), (-1, -2)])[0], "progression")
        self.assertEqual(t.price([(0, 0), (1, 2), (2, 1)]), 1)

    def test_finite_support(self):
        # Exhaust all rank-one arrays over torsion of both parities.
        # Infinite-order angular separation need not persist on a finite cyclic group.
        for p in (17, 18):
            self.check_support(p)

    def check_support(self, p):
        for index, L in enumerate(
            [
                [(0, 0), (1, 2), (2, 1)],
                [(0, 0), (1, 2), (-1, -2)],
                [(1, 0), (1, -1), (0, -1)],
            ]
        ):
            seen = set()
            for a, b, c in product(range(p), repeat=3):
                x = (a, b, c, (a + b - c) % p)
                seen.add(
                    tuple(
                        tuple(
                            sorted(
                                (u + i * A + j * B) % p
                                for u, (i, j) in zip(x, t.ORDER, strict=True)
                            )
                        )
                        for A, B in L
                    )
                )
            self.assertEqual(
                len(seen) == p**3,
                t.price(L) > 0 or (index == 2 and p % 2 == 1),
                (L, p, len(seen)),
            )

    def test_signed_obstruction(self):
        # All choices of three nontrivial signed matchings, one angular axis.
        for g in product(
            [
                tuple(i * s for i, s in zip(pi, eps, strict=True))
                for pi in permutations([1, 2])
                for eps in product([1, -1], repeat=2)
                if pi != (1, 2) or eps != (1, 1)
            ],
            repeat=3,
        ):
            r = t.certificate(1, g)
            self.assertLess(*r["ranks"])

    def test_reversal(self):
        for k in range(1, 5):
            flips = list(product([-1, 1], repeat=k))
            for s in range(-2, 4):
                powers = [100] + list(range(1, k + 1))

                def data(b, s=s, flips=flips, powers=powers):
                    u = [
                        b
                        + sum(
                            (m + x * s) * z
                            for x, (m, z) in enumerate(
                                zip(powers[1:], f, strict=True), start=1
                            )
                        )
                        for f in flips
                    ]
                    return Counter(map(abs, u))

                self.assertEqual(data(100), data(-100))

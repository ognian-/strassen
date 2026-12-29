"""Independent power-trace and integral price controls."""

import unittest
from itertools import permutations, product
from math import prod

from composition.lvii_pilot.gln.induction import integral, metrics, signed_trace


def orbits(p):
    S = set(range(len(p)))
    while S:
        z = S.pop()
        orbit = [z]
        x = p[z]
        while x != z:
            S.remove(x)
            orbit.append(x)
            x = p[x]
        yield orbit


class InductionTest(unittest.TestCase):
    def test_signed(self):
        for h in range(1, 6):
            w = [(i + 1, 2 - i, -2) for i in range(h)]
            for p in permutations(range(h)):
                self.assertEqual(
                    signed_trace(w, (0, 1, 1), p),
                    prod(
                        sum(
                            sign * prod(w[i][j] for i in o)
                            for j, sign in enumerate([1, -1, -1])
                        )
                        for o in orbits(p)
                    ),
                )

    def test_minimum(self):
        cases = []
        for n in range(1, 8):
            for r in product([0, 1], repeat=n):
                b, F, S = metrics(r, [n])
                self.assertEqual(sum(b), n)
                self.assertEqual(S, min(sum(r), n - sum(r)))
                self.assertEqual(
                    F, [sum(r[i] > r[i - j] for i in range(n)) for j in range(n)]
                )
                self.assertGreaterEqual((n - 1) * max(F), ((n + 1) // 2) * S)
                if S > max(F):
                    cases.append(n)
        self.assertEqual(min(cases), 6)

    def test_integral(self):
        for D in [[2, 12], [4, 6], [1, 1]]:
            self.assertEqual(
                integral(D, [0, 1, 2], [3])["joint"],
                {(2, 12): 36, (4, 6): 36, (1, 1): 1}[tuple(D)],
            )
        self.assertEqual(integral([1, 1, 3], [0, 1, 0, 1, 2, 3], [2, 4])["joint"], 3**4)

    def test_unequal_clocks(self):
        # Nonnegative indicators with two separate rotations.
        for r in product([0, 1], repeat=5):
            out = integral([1, 5], r, [2, 3])
            self.assertEqual(out["joint"], out["sitewise"])


if __name__ == "__main__":
    unittest.main()

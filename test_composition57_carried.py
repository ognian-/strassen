from itertools import product
from math import gcd
from unittest import TestCase

from composition.fiftyseven import carried as c
from composition.fortyseven.common import past


class SignedEdges(TestCase):
    def test_examples(self):
        D = past(57, "carried")
        self.assertEqual(len(D["edges"]), 132)
        self.assertEqual(sum(sum(n for k, n in z[-1]) for z in D["edges"]), 82336)
        for i, t in enumerate(D["five"]):
            N = t["period"]
            for j, H in enumerate(t["tests"]):
                self.assertEqual(sum(v[0] for v in H), 1)
                for out, cost, labels, steps, w in H:
                    self.assertEqual(cost, i + 1)
                    self.assertEqual(len(steps), 3 + i - j)
                    self.assertEqual(
                        set(labels) - c.EDGES - {1},
                        set() if j == 0 else [{105}, {231}][i],
                    )
                    self.assertEqual(bool(out), [N // gcd(N, v) for v in w] == labels)
                    for a, b, r in steps:
                        self.assertEqual((w[a] + w[b] - w[r]) % N, 0)

    def test_transfer(self):
        for p, a, b in [(11, 2, 3), (5, 7, 2), (7, 3, 2)]:
            for k, sign in product([2, 3, 4], (-1, 1)):
                for v in range(1, p):
                    X, Y = c.point(p, 1, a, 1), c.point(p, v, b, 1)
                    n, _, r = c.protocol(p, a, b, X, Y, k, sign)
                    self.assertEqual(bool(n), v == k * sign % p)
                    # Directly enumerate both layers, without chart formulas.
                    S = [z for z in range(c.N) if c.order(z) == p * r]

                    def reach(x, u, l):
                        return x == u if l == r else c.order(u - x) == l * r

                    self.assertEqual(
                        n,
                        sum(
                            reach(X, u, a) and reach(Y, sign * k * u % c.N, b)
                            for u in S
                        ),
                    )

"""Independent orbit and chain checks for simultaneous ordered charts."""

import unittest
from collections import Counter
from itertools import permutations, product
from math import comb, factorial, gcd, lcm

from composition.lvii_pilot.gln import collision as c


class CollisionTests(unittest.TestCase):
    def test_strict_order(self):
        for m in range(1, 6):
            self.assertEqual(c.failure(m), factorial(m) - 1)
            for p in c.folded.partitions(m + 1):
                M = c.marks(p, m)
                for order in permutations(range(m)):
                    U = c.ordered(p, order)
                    self.assertEqual({s & U for s in M}, set(c.subsets(U)))
                    for s in M:
                        for i in range(m):
                            self.assertIn(s & ~(1 << i), M)
                for s in M:
                    support = {j for j in range(m) if 1 << j & s}
                    allowed = [
                        o
                        for o in permutations(range(m))
                        if set(o[m - len(support) :]) == support
                    ]
                    self.assertEqual(comb(m, len(support)) * len(allowed), factorial(m))
                    self.assertTrue(all(c.ordered(p, o) & s == s for o in allowed))

    def test_exact_support(self):
        for m in range(1, 5):
            f = (1 << m) - 1
            q = c.specialize(m)
            self.assertEqual(q[0][-1], q[1][-1])
            self.assertEqual(q[1][-1], [1] + [0] * m)
            self.assertEqual(q[2][-1][0], len(list(c.folded.partitions(m))))
            for p in c.folded.partitions(m + 1):
                Y = c.marks(p, m)
                for s in Y:
                    v = {t: int(s == t) for t in Y}
                    for order in (range(m), reversed(range(m))):
                        w = v
                        for j in order:
                            U = c.transfer(Y, 1 << j, w)
                            w = {t: w[t] - U[t] for t in Y}
                        self.assertEqual(
                            w,
                            {
                                t: ((-1) ** (m - s.bit_count()) if t == f else 0)
                                for t in Y
                            },
                        )

    def test_product_orbits(self):
        for n, k in [(2, 3), (3, 3), (4, 2), (5, 1)]:
            P = list(permutations(range(n)))
            maximum = 1
            for A in product(range(1, 1 << n), repeat=k):
                H = [p for p in P if all(c.release.moved(a, p) == a for a in A)]
                tuples = product(*[[j for j in range(n) if a >> j & 1] for a in A])
                seen = set()
                index = 0
                for t in tuples:
                    if t not in seen:
                        orbit = {tuple(p[i] for i in t) for p in H}
                        index = gcd(index, len(orbit))
                        seen.update(orbit)
                mult = Counter(
                    sum(1 << i for i, a in enumerate(A) if a >> j & 1) for j in range(n)
                )
                self.assertEqual(c.cell_gcd([mult[z] for z in range(1 << k)], k), index)
                maximum = lcm(index, maximum)
            self.assertEqual(c.multiplier(n, k), maximum)

    def test_stable_price(self):
        for s in range(1, 16):
            vals = [1]
            for i in range(1, s + 1):
                vals.append(
                    lcm(*(lcm(*range(1, j + 1)) * vals[i - j] for j in range(1, i + 1)))
                )
            self.assertEqual(vals[s], c.multiplier(s, s))
            self.assertEqual(c.multiplier(s, 1), lcm(*range(1, s + 1)))
            self.assertEqual(factorial(s) % vals[s], 0)
            self.assertEqual(vals[s] == factorial(s), s < 4)
        self.assertEqual([c.multiplier(9, k) for k in (1, 2, 3)], [2520, 5040, 15120])
        self.assertEqual(c.cell_gcd([0, 2, 3, 5], 2), 1)
        self.assertEqual(c.cell_gcd([0, 2, 3, 0], 2), 6)

    def test_transport(self):
        for m in range(1, 5):
            for p in permutations(range(m)):
                r = len(c.release.loops(p))
                a, _, _, d = c.egf(r, 3)
                V = c.trace_cycles(p, tuple(range(3)))
                self.assertEqual(V[0], 3 * a)
                self.assertEqual(V[1], 3 * c.egf(r, 3)[2])
                self.assertEqual(V[2], c.trace_direct(p, tuple(range(3)))[2])
                self.assertGreaterEqual(V[2], 3 * d)
                for tau in ((0, 1), (1, 0), (0, 1, 3, 2)):
                    self.assertEqual(c.trace_cycles(p, tau), c.trace_direct(p, tau))


if __name__ == "__main__":
    unittest.main()

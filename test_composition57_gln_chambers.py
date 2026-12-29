"""Independent checks for the finite-cover comparison in the GLn review."""

import unittest
from itertools import combinations, pairwise, product
from math import gcd

from composition.lvii_pilot.gln import chambers as c


def determinantal_divisors(A):
    divisors = [1]
    for m in range(1, len(A) + 1):
        choices = list(combinations(range(len(A)), m))
        g = 0
        for r, v in product(choices, repeat=2):
            g = gcd(g, c.det([[A[i][j] for j in v] for i in r]))
        divisors.append(g)
    return [b // a for a, b in pairwise(divisors)]


class ChamberTests(unittest.TestCase):
    def test_involutions(self):
        # Exhaust the words themselves below the BFS optimum.
        pairs = {0: [(c.POINTS, c.POINTS)]}
        for k in range(1, 6):
            pairs[k] = [c.mul(c.gen(a), u) for a in "xXy" for u in pairs[k - 1]]
        for k in range(6):
            for i in range(k + 1):
                for a, b in product(pairs[i], pairs[k - i]):
                    x, y = c.joint(a, b)
                    self.assertEqual(x, y)
        self.assertEqual(c.joint(c.word("Xyx"), c.word("yxy")), (1, 0))
        self.assertEqual(c.joint(c.word("y"), c.word("yxyXyxyX")), (1, 3))

    def test_atlas(self):
        # The point line and complement actions have different mod-2 ranks.
        C = c.explicit()["incidence"]
        R = c.minus(C, [[1] * 7 for _ in range(7)])
        H = c.grades()["sign"]
        self.assertEqual(determinantal_divisors(C), [1, 1, 1, 1, 2, 2, 6])
        self.assertEqual(determinantal_divisors(R), [1, 1, 1, 2, 2, 2, 4])
        self.assertEqual(determinantal_divisors(H), [1, 2, 2, 2, 4, 4, 4])

    def test_prices(self):
        for q, d in [(2, 3), (2, 4), (3, 3), (4, 3), (5, 4)]:
            L, _, k, n = c.parameters(q, d)
            seen = set()
            for a, x in product(range(1, k + 1), repeat=2):
                if a * x > k:
                    continue
                for b in range(-k, 2):
                    m = k * a + n * b
                    if m and L * a * x % m == 0 and (L * a * x // m - k * x) % n == 0:
                        seen.add((abs(m) * a ** (n - 1), L * a * x))
            low = [
                z
                for z in seen
                if not any(w != z and w[0] <= z[0] and w[1] <= z[1] for w in seen)
            ]
            self.assertEqual(sorted(low), [(k, L * k), (q * L, q * L)])
        # At r=4 in the plane over F_3, k=4 is distributed among
        # several invariant factors. A single cyclic factor would cost 12.
        self.assertEqual([x[:2] for x in c.price(3, 3, 4)], [[4, 6], [9, 3]])

    def test_lifts(self):
        for n in range(3, 14):
            for a, b in product(range(1, n), repeat=2):
                if gcd(a * b, n) > 1:
                    continue
                M, Z = c.lift([a, b, pow(a * b, -1, n)], n)
                self.assertEqual(c.det(M), 1)
                self.assertEqual(c.det(Z), 1)
        self.assertEqual(c.grades()["card"], 294)


if __name__ == "__main__":
    unittest.main()

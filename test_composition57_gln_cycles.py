"""Verify the finite signed projection, the cycle grouping and the shuffle losses."""

import unittest
from itertools import permutations, product
from math import factorial, prod

from composition.lvii_pilot.gln import cycles as c


class CycleTests(unittest.TestCase):
    def test_powers(self):
        for m in range(1, 6):
            for p in permutations(range(m)):
                loops = c.release.loops(p)
                data = c.grouping(p)
                self.assertEqual(
                    data["grouped_rank"], prod((1 << v.bit_count()) - 1 for v in loops)
                )
                X = set(range(1 << m))
                for k, v in enumerate(data["trace"], 1):
                    q = c.power(p, k)
                    # Matrix trace by pulling back a point indicator and applying the product.
                    direct = 0
                    for a in X:
                        b = c.release.moved(a, q)
                        for s in range(1 << len(loops)):
                            clearing = sum(z for j, z in enumerate(loops) if s >> j & 1)
                            direct += (-1) ** s.bit_count() * ((b & ~clearing) == a)
                    self.assertEqual(v, direct)

    def test_divisor_projection(self):
        for m in range(1, 6):
            for n in range(7):
                self.assertEqual(
                    c.polarization(m, n),
                    sum(len(set(a)) == m for a in product(range(m), repeat=n)),
                )
                P = c.term_counts(m, n)
                self.assertEqual(
                    sum(a for t, a in P.items() if all(t)), c.polarization(m, n)
                )
                for t, a in P.items():
                    self.assertEqual(a * prod(factorial(i) for i in t), factorial(n))
        self.assertEqual(c.controls()["entry_00_to_11"], [1, 0, 1])

    def test_tied_maps(self):
        x = c.directional(3)
        self.assertEqual(x["tied"], [1, 1])
        self.assertEqual(x["changed_arrows"], [0, 0])
        for n in (3, 4):
            q = c.directional(n)
            self.assertEqual(q["tied"], [1] + [0] * (n - 3) + [1])
            self.assertEqual(q["trace"], 1 + (-1) ** (n - 2))
        self.assertEqual(c.cube(2, (1, 0))["unoriented"], 2)

    def test_simple_roots(self):
        D = c.dynkin(c.cartan_product(4, [(i, 3) for i in range(3)]), (1, 2, 0, 3))
        self.assertEqual(D["positive_heights"], [1, 1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 5])
        self.assertEqual(D["roots"]["cycles"], [1] * 6 + [3] * 6)
        self.assertEqual(D["simple"]["cycles"], [1, 3])
        self.assertEqual(D["highest_scalar"], 194264327824450543586947129933824000000)
        # Standard realization using all +/- e_i +/- e_j.
        u = [3, 2, 1, 0]
        self.assertEqual(
            sorted(
                a * u[i] + b * u[j]
                for i in range(4)
                for j in range(i + 1, 4)
                for a, b in product([-1, 1], repeat=2)
                if a * u[i] + b * u[j] > 0
            ),
            D["positive_heights"],
        )


if __name__ == "__main__":
    unittest.main()

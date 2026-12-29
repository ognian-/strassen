"""Independent checks for coincident columns, signed sums and integral denominators."""

from functools import reduce
from itertools import product
from math import gcd, lcm
from unittest import TestCase

from composition.lvii_pilot.gln import selectors as s


class SelectorsTest(TestCase):
    def test_equal_columns(self):
        for k, e in product(range(3), range(2)):
            x, y = s.frames()[8 * k + e]
            a, b = s.frames()[8 * k + e + 2]
            target = set(zip(s.i.action(a), s.i.action(b), strict=True))
            self.assertTrue(
                any(
                    all((v - w) % 8 == 0 for v, w in zip(x, p, strict=True))
                    and len({(v - w) % 8 for v, w in zip(y, q, strict=True)}) == 1
                    and (y[0] - q[0]) % 4 == 0
                    for p, q in target
                )
            )

    def test_nested_prices(self):
        t, f = s.families()
        sph = s.spherical() + [r[0] for r in t]
        # Independent generation by multiplying one allowed reading at a time.
        for name, cost in zip(f, (3 * 2**24, 2**18, 2**14, 2**12, 2048), strict=True):
            terms = sph + f[name]
            R = s.basis([s.ONE])
            for _ in range(10):
                H = s.basis(s.mul(x, y) for x in s.rows(R) for y in [s.ONE, *terms])
                if H == R:
                    break
                R = H
            else:
                self.fail(name)
            self.assertEqual(reduce(lcm, (int(q.q) for q in H.inv()), 1), cost)

    def test_witness(self):
        t, f = s.families()
        m = s.close([a for a, _, _ in t] + s.spherical() + f["rotations"])

        def contrast(v):
            return sum(
                (-1) ** (e + r) * x
                for (k, r, e), x in zip(s.POINTS, v, strict=True)
                if r < 2
            )

        self.assertEqual(gcd(*(contrast(r) for r in s.rows(m))), 2048)
        self.assertTrue(all(v.is_Integer for v in m.inv() * 2048))

    def test_saturated(self):
        # The unrotated geometric weights for c=1 and E1 agree on all orbits.
        H = s.basis(s.orbit_sums())
        L = [0, 1, 8, 9, 16, 17]
        self.assertEqual(H.cols, 18)
        A = s.basis(tuple(row[i] for i in L) for row in s.rows(H))
        self.assertEqual(abs(int(A.det())), 2**18)
        self.assertEqual(s.w.smith(A), [1, 4, 4, 16, 16, 64])

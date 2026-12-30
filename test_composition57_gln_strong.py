from fractions import Fraction
from itertools import product
from unittest import TestCase

from composition.lvii_pilot.gln import strong as s
from composition.lvii_pilot.gln.ramified import Truncation


class FilteredTests(TestCase):
    def test_faces(self):
        s.basis_check()
        self.assertEqual(s.faces(s.spectrum(-3)), s.faces(s.spectrum(0)))
        self.assertEqual(s.faces(s.prior(-3, 3)), s.faces(s.prior(3, 3)))
        self.assertNotEqual(s.faces(s.prior(-3, 3)), s.faces(s.spectrum(-3)))

    def test_profiles(self):
        self.assertEqual(
            s.paired(0)["exponents"], [i for i in [0, 4, 8, 12] for _ in range(5)]
        )
        self.assertEqual(
            s.paired(-3)["exponents"],
            [0] * 5 + [1] * 4 + [4] + [5] * 3 + [8] * 2 + [9] * 3 + [12] * 2,
        )
        self.assertEqual(s.bounds(4, 3)[19:], [78, 90])
        self.assertEqual(s.bounds(5, 2)[20], 130)
        self.assertEqual(s.bounds(7, 6)[20], 150)

    def test_exact_ring(self):
        for p, e, h in ((2, 2, 7), (3, 2, 3), (5, 3, 2), (7, 1, 3)):
            r = Truncation(p, e, h)
            self.assertEqual(r.term(e), r.term(0, p))
            for i, j in product(range(h + 1), repeat=2):
                v = r.mul(r.term(i, p + 1), r.term(j, Fraction(1, p + 1)))
                self.assertEqual(v, r.term(i + j))
                self.assertEqual(r.order(v), min(h, i + j))
                self.assertEqual(r.mul(r.down(v, i), r.term(i)), v)
                self.assertEqual(
                    r.smith([[r.term(i), r.term(j)], [r.zero, r.term(j)]]),
                    sorted([i, j]),
                )

    def test_smith_via_image_counts(self):
        # Exhaust the residue modules, recovering every elementary exponent
        # through kernel cardinalities, without a pivot procedure.
        for h in range(1, 6):
            r = Truncation(2, 2, h)
            o, r1, r2, z = r.term(0), r.term(1), r.term(2), r.zero
            with self.subTest(h=h):
                for a, b, c, d in product([o, r1, r2, z], repeat=4):
                    v = r.smith([[a, b], [c, d]])
                    vals = tuple(product(*(range(k) for k in r.mods)))
                    ker = sum(
                        r.mul(a, x) == r.mul(b, y) and r.mul(c, x) == r.mul(d, y)
                        for x, y in product(vals, repeat=2)
                    )
                    self.assertEqual(ker, 2 ** sum(v))

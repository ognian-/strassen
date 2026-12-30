from math import comb, lcm
from unittest import TestCase

from composition.lvii_pilot.gln import crystal as c


class FilteredPairTests(TestCase):
    def test_all_labels(self):
        for m in (3, 4):
            t = c.labels(m)
            for x in t:
                self.assertEqual(c.toggle(c.toggle(x, m), m), x)
                self.assertEqual(c.sign(x, m), -c.sign(c.toggle(x, m), m))
            self.assertEqual(c.check_matchings(m)["matchings"], 15 if m == 3 else 105)

    def test_six_labels(self):
        r = c.all_subsets()
        self.assertEqual(r["subsets"], 2**20)
        self.assertEqual(r["gap_numerators"][0], 2)
        self.assertEqual(min(k for k in r["gap_numerators"] if k), 1)
        self.assertEqual(min(r["projection_changed"]), 4)
        self.assertEqual(min(r["intersection_changed"]), 8)
        self.assertEqual(
            len(set(c.check_eigenvalues(3, c.labels(3), 4, 3)["offset_numerators"])), 1
        )

    def test_price(self):
        for m in range(2, 70):
            self.assertEqual(
                lcm(*range(1, m + 2)),
                lcm(*((m + 1) * comb(m, j) for j in range(m + 1))),
            )


class OffMiddleTests(TestCase):
    def test_denominators(self):
        from fractions import Fraction

        for n in range(6, 75):
            for m in range(3, n // 2 + 1):
                t = n - m + 1
                direct = lcm(
                    *(
                        Fraction(t - m, t * comb(t - 1, j)).denominator
                        for j in range(m + 1)
                    )
                )
                self.assertEqual(direct * (t - m), lcm(*range(t - m, t + 1)))

    def test_projector_and_extra_symmetry(self):
        for n in (6, 7, 8):
            m, t = 3, n - 2
            pts = tuple(map(frozenset, c.combinations(range(n), m)))
            faces = tuple(map(frozenset, c.combinations(range(n), m - 1)))
            d = c.sp.Matrix([[int(a <= x) for x in pts] for a in faces])
            scale = lcm(*range(t - m, t + 1)) // (t - m)
            s = [
                (-1) ** j * scale * (t - m) // (t * comb(t - 1, j))
                for j in range(m + 1)
            ]
            p = c.sp.Matrix([[s[len(x - y)] for y in pts] for x in pts])
            self.assertEqual(p * p, scale * p)
            self.assertEqual(p.trace(), scale * (len(pts) - len(faces)))
            self.assertEqual(d * p, c.sp.zeros(*d.shape))
            self.assertEqual(d.rank(), len(faces))
            if n == 7:
                all_seven = frozenset(range(n))
                # Swap 0 with the missing eighth label. At m=3 the sign is +1.
                extra = [pts.index(x if 0 in x else all_seven - x - {0}) for x in pts]
                self.assertEqual(p, p.extract(extra, extra))
                self.assertEqual(sum(i == j for i, j in enumerate(extra)), 15)
                self.assertTrue(
                    any(
                        len(x - y) != len(pts[extra[i]] - pts[extra[j]])
                        for i, x in enumerate(pts)
                        for j, y in enumerate(pts)
                    )
                )

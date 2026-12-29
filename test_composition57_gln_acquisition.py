"""Verify compulsory subspaces and the two physical purchases."""

from itertools import permutations, product
from unittest import TestCase

from composition.lvii_pilot.gln import acquisition as ac
from composition.lvii_pilot.gln import arity as a
from composition.lvii_pilot.gln import selectors as s


class PurchaseTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.e, cls.o = a.choices()
        cls.H = s.close(a.union(cls.e.values()) | a.union(cls.o.values()))

    def test_inverse(self):
        for x, y, z, j in product(range(4), range(4), range(2), range(4)):
            g = (x, y, z, j)
            self.assertEqual(ac.op(ac.power(g, 3), g), (0, 0, 0, 0))

    def test_deficits(self):
        out = ac.necessity(self.H, self.e, self.o)
        self.assertEqual(out["free_spherical"]["dimension"], 15)
        self.assertEqual(
            set(out["unassisted"]["deficit"]), {"-", "T", "O1", "O2", "O3", "O11"}
        )
        V, f = ac.quotient(self.H, [])
        c, d = self.e[next(iter(self.e))].copy(), self.o[(1, 0, 1)].copy()
        for x, y in product(sorted(c)[:20], sorted(d)[:20]):
            v = f(s.mul(x, y)) ^ (f(x) if y[0] % 2 else 0) ^ (f(y) if x[0] % 2 else 0)
            self.assertEqual(len(ac.reduce_bits((*V, v))), len(V))

    def test_purchases(self):
        for example in [ac.FIVE, ac.SIX]:
            r = ac.paid(example, self.e, self.o, self.H)
            self.assertIn((r["once"], r["slots"]), [(8, 23), (9, 21)])
            for tri in example:
                calls = [ac.compare(t, self.e, self.o) for t in permutations(tri)]
                self.assertEqual(len({name for name, _ in calls}), 1)
                N = s.basis(calls[0][1])
                for name, L in calls[1:]:
                    self.assertEqual(s.basis(L), N, name)

    def test_repeated_mark(self):
        for v in ac.MARKS:
            d = ac.MARKS[v][0]
            self.assertEqual((ac.MARKS[v][1][3] + 2 * ac.MARKS[v][1][2]) % 4, d)
        self.assertEqual(len(set("".join(ac.FIVE))), 5)
        self.assertEqual(len(set("".join(ac.SIX))), 6)

"""Independent orbit sizes and integral closure comparisons for short tuples."""

from itertools import product
from unittest import TestCase

from composition.lvii_pilot.gln import arity as a


class ArityTest(TestCase):
    def test_subgroups(self):
        support = [a.span(u, v) for u, v in a.maxpairs()]
        self.assertEqual(len(set(support)), 16)
        for x, y in product(a.U, repeat=2):
            self.assertTrue(any(x in S and y in S for S in support))
        self.assertFalse(any(S <= T for S in support for T in support if S != T))

    def test_quarter(self):
        # Direct integral weights, including those with increased stabilizer on reduction.
        inputs = a.assigned()
        y = [a.act(t, (3, 1, 1)) for t in inputs]
        rows = a.odd_tables([y])[0]
        M = a.s.basis(rows)
        U = set()
        for v in product(range(-4, 5), repeat=4):
            if sum(v) % 2:
                continue
            orbit = frozenset(a.m.act(g, v) for g in a.m.central())
            U.add(orbit)
        alt = a.s.basis(
            tuple(sum((1, 0, -1, 0)[a.i.dot(v, t) % 4] for v in O) for t in y)
            for O in U
        )
        self.assertEqual(alt, M)

    def test_nested_prices(self):
        e, b = a.choices()
        v = a.union(e.values())
        w = a.union(b.values())
        self.assertEqual(
            a.s.close(v | w), a.s.close(a.s.rows(a.s.close(v)) + a.s.rows(a.s.close(w)))
        )
        special = a.s.close(v | w)
        whole = a.m.formulas(a.m.normalized())[0]
        self.assertTrue(all(u.is_Integer for u in whole.inv() * special))
        self.assertFalse(all(u.is_Integer for u in special.inv() * whole))
        self.assertEqual(
            a.s.profile(special)["prices"],
            [256] * 4 + [128] * 4 + [256] * 4 + [128] * 4 + [256] * 4 + [128] * 4,
        )

    def test_swapping_even_orientation(self):
        # A fourth argument has a different permission. Check signed lifts against
        # the 192 actual Weyl summands on ordinary and repeated columns.
        keys, vals, owner, theta = a.angles()
        for q in (
            ((1, 1, 1, 1), (1, 1, 1, 1), (1, 1, 1, 1)),
            ((1, -1, 1, 1), (2, 0, 2, 2), (1, 1, 0, 0)),
            ((2, 2, 0, 0), (0, 0, 2, 2), (1, -1, 1, 1)),
            ((0, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0)),
        ):
            x, y, z = q
            j = owner[
                (256 * keys[a.i.key(x)] + keys[a.i.key(y)]) * 8
                + vals[tuple(t % 2 for t in z)]
            ]
            W = list(zip(*map(a.i.action, q), strict=True))
            h = 192 // len(set(W))
            R = tuple(
                sum(
                    (1, 0, -1, 0)[
                        sum(a.i.dot(k, t) for k, t in zip(u, F, strict=True)) % 4
                    ]
                    for u in set(W)
                )
                for F in a.frames()
            )
            self.assertEqual(theta[j], tuple(h * v for v in R))

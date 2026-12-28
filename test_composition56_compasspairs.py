from decimal import Decimal as D
from decimal import localcontext
from fractions import Fraction as Q
from itertools import product
from unittest import TestCase

from composition.fiftyfive._moments import cycle
from composition.fiftysix import compasspairs as c
from composition.fiftysix import slotguard as s
from composition.fiftysix import twolimits as t


class Compass(TestCase):
    def test_adjacent(self):
        # Nonzero lag two exercises the shared event.
        u, v = [
            tuple(1 if i == "+" else -1 for i in w)
            for w in ("++++++-+------++--", "++++++-++---+-----")
        ]
        self.assertEqual(c.power(u), c.power(v))
        d = [a - b for a, b in zip(c.power(c.alt(u)), c.power(c.alt(v)), strict=True)]
        self.assertEqual(d[2], 8)
        x, y = [cycle(w, 8)[8][0][0] for w in [u, v]]
        self.assertEqual(Q(str(x - y)), c.formula(d))

    def test_marked(self):
        v = [-2, 2, 2, -2, 0, 2, -2, 0]
        vals = [
            sum(i * j for i, j in zip(v, s, strict=True))
            for s in product((0, 1), repeat=8)
            if not any(x * y for x, y in zip(s, s[1:] + s[:1], strict=True))
        ]
        self.assertEqual(s.trace(v), [sum(t**k for t in vals) for k in range(3)])

    def test_reverse(self):
        x, y = c.least(16)
        self.assertGreater(s.compare(x, y)["difference"], 0)
        self.assertLess(
            c.formula(
                [
                    a - b
                    for a, b in zip(c.power(c.alt(x)), c.power(c.alt(y)), strict=True)
                ]
            ),
            0,
        )

    def test_limit(self):
        with localcontext() as ctx:
            ctx.prec = 125
            z = t.alternating()
            for u in (D(1), z):
                a, k, _ = t.base(u)
                m = 11
                self.assertLess(abs(t.normalized(u, m, t.LOW) - k**6), D("1e-7"))
                self.assertGreater(a, D("2.41"))

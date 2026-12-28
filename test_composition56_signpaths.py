from collections import Counter
from decimal import Decimal
from itertools import combinations, product
from unittest import TestCase

from composition.fiftysix import rayorders as r
from composition.fiftysix import signpaths as g
from composition.lvi_pilot import guardlength as old


class Signs(TestCase):
    def test_subsequences(self):
        for w in g.family(8):
            n = sum(
                "".join(w[j] for j in c) in ("AAB", "ABB")
                for c in combinations(range(len(w)), 3)
            )
            self.assertEqual(g.difference(w), n % 2)

    def test_continuation(self):
        worst = 0
        for g0, word in g.futures():
            self.assertEqual(g.compose(word), g0)
            _first, rev = g.least(g0)
            self.assertTrue(rev)
            worst = max(worst, len(rev[0]))
        self.assertEqual(worst, 6)

    def test_realized(self):
        def val(u, b):
            return u + Decimal(u * u + 4 * b * b).sqrt()

        for u, b, v, c in product(range(1, 6), repeat=4):
            self.assertEqual(r.compare(u, b, v, c), r.sign(val(u, b) - val(v, c)))

    def test_trace(self):
        for w in ["ABBA", "BAAB", "AAABBABB", "AABAABBB"]:
            self.assertEqual(r.trace(r.sequence(w, 0)), dict(old.trace(w)))
        w = "AAAAABBABBBB"
        for i in range(7):
            v = r.sequence(w, i)
            want = Counter()
            for b in product((0, 1), repeat=7):
                if not any(x * y for x, y in zip(b, b[1:] + b[:1], strict=True)):
                    want[sum(a * (2 * q - 1) for a, q in zip(v, b, strict=True))] += 1
            self.assertEqual(r.trace(v), dict(want))

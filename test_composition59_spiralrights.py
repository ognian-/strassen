import itertools
import unittest

from composition.fiftynine.spiralrights import read, windows


class Windows(unittest.TestCase):
    def test_histories(self):
        D = read("spiralrights", 59)["windows"]
        self.assertEqual(len(D["seven"]), 61)
        tab, s = windows()
        for k, (menu, trees) in enumerate(D["witness"]):
            self.assertEqual(len(menu), 8 + 2 * k)

            def follow(j, t, bad, spent, menu=menu, k=k):
                if isinstance(t, int):
                    self.assertEqual(j, t)
                    return
                q = t[0]
                self.assertIn(q, menu)
                self.assertNotIn(s[q], spent)
                r = 2 - (tab[q] >> j & 1)
                follow(j, t[r], bad, spent | {s[q]})
                if not bad:
                    follow(j, t[3], True, spent | {s[q]})
                    if k:
                        follow(j, t[3 - r], True, spent | {s[q]})

            for i in range(16):
                follow(i, trees[1 - (tab[78] >> i & 1)], False, {s[78]})

    def test_slopes(self):
        D = read("spiralrights", 59)["faces"]
        for z in D.values():
            self.assertEqual(z["states"], 12)
            self.assertEqual(z["starts"], 3)
            self.assertEqual(len(z["periodic"]), 2)
        self.assertEqual(len(D["3/busy"]["periodic"][0]), 6)

    def test_move_price(self):
        from fractions import Fraction as Q
        from functools import cache

        from composition.fiftysix.reserved import trips

        def total(f, w, p, k, kind):
            edges = trips((1, 2), kind, 2, 1)

            def move(x, y):
                return sum(
                    w + p * (b == 4) for a, b in zip(x, y, strict=True) if a != b
                )

            def service(x, U):
                return (
                    1
                    + sum(U - {4})
                    + f * sum(a != b for a, b in zip(x, (2, 3, 3), strict=True))
                )

            @cache
            def price(x, U, r):
                now = service(x, U)
                if not r:
                    return now
                return min(
                    max(
                        now,
                        move(x, b) + service(b, U | set(b)),
                        move(x, t) + move(t, y) + price(y, U | set(t) | set(y), r - 1),
                    )
                    for b, t, y in edges[x]
                )

            return min((4 in x) * p + price(x, frozenset(x), k) for x in edges)

        for f, w, D, spans in (
            (Q(1), Q(1, 78), Q(3), ((Q(4, 13), Q(49, 156)), (Q(9, 26), None))),
            (
                Q(9, 10),
                Q(1, 1000),
                Q(2527, 1000),
                ((Q(0), Q(173, 3000)), (Q(297, 1000), Q(299, 1000)), (Q(3, 10), None)),
            ),
        ):
            points = sorted(
                {Q(0), Q(1)} | {x for row in spans for x in row if x is not None}
            )
            points += [(x + y) / 2 for x, y in itertools.pairwise(points)]
            for p in points:
                if not p:
                    continue
                q = 5 + f + min(11 * p, p + D)
                self.assertEqual(
                    total(f, w, p, 10, "busy") < q,
                    any(x < p and (y is None or p < y) for x, y in spans),
                )

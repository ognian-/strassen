"""Independent cuts, signatures, moving jobs and intermediate bills."""

import unittest
from itertools import permutations, product

from composition.fiftyfour import hallcut, hallprice, movers, rankholes
from composition.fiftyfour._hall import (
    arc_count,
    representative,
    slots,
    states,
    to_rooks,
    update,
    words,
)
from composition.fiftyfour.common import past


def literal(F, m):
    return any(
        all(a <= x <= b for (a, b), x in zip(F, order))
        for order in permutations(range(1, m + 1), len(F))
    )


class TestIntervals(unittest.TestCase):
    def test_codes(self):
        for m in range(1, 6):
            for n in range(1, m + 1):
                for w in words(m + 1):
                    t = n - max(w)
                    if t < 0 or arc_count(w) < m - n:
                        continue
                    u = hallcut.code(m, n, t, word=w)
                    self.assertLess(u, states(m, n, t))
                    self.assertEqual(hallcut.code(m, n, t, index=u), w)
                    F = representative(w, m - n)
                    self.assertTrue(literal(F, m))
                    self.assertEqual(
                        hallcut.direct(F, m, n), hallcut.profile(to_rooks(w))
                    )

    def test_noninterval_union(self):
        # Nonempty time gaps are not charged to disconnected name sets.
        for F in product(slots(3), repeat=3):
            values = [hallcut.direct((a,), 3, 3) for a in F]
            self.assertEqual(
                hallcut.combine(3, 3, 3, *values) is not None, literal(F, 3)
            )

    def test_moves(self):
        for k in range(4):
            W = slots(3)
            for F in product(W, repeat=k):
                if k == 3:
                    continue
                L, C = movers.layers(3, F, 3 - k)
                cert = movers.certificate(k, 3 - k, L, C)
                for G in product(W, repeat=3 - k):
                    J = F + G
                    ok = all(
                        len(
                            {
                                x
                                for i, (l, r) in enumerate(J)
                                if s >> i & 1
                                for x in range(l, r + 1)
                            }
                        )
                        >= s.bit_count()
                        for s in cert
                    )
                    self.assertEqual(literal(J, 3), ok)

    def test_sharp_layers(self):
        for k in range(1, 12):
            self.assertEqual(
                [movers.clusters(k, d)[-1] for d in range(5)],
                [1, k + 1, 3 * k // 2 + 1, 2 * k, 2 * k],
            )
        p = past(54, "movers")
        self.assertEqual(sum(x[3] for x in p["minimum"]), 2301233)
        for k, m, F, C in p["extreme"]:
            L, D = movers.layers(m, F, 2)
            self.assertEqual(L, 1)
            self.assertEqual(movers.price(2, D), k + 2)

    def test_diagonal(self):
        for slack in (0, 1):
            X = rankholes.missing(4, (0, 1, 2, 3), (3, 2, 1, 0), slack)
            self.assertEqual(X, {(12, 0), (14, 0), (15, 0)})
            self.assertEqual(
                rankholes.relative(4, (), (), slack), {(0, 2), (0, 3), (0, 4)}
            )
        self.assertIn(
            (16, 2), rankholes.missing(9, (2, 4, 0, 1, 8), (3, 8, 7, 0, 1), 0)
        )

    def test_chain(self):
        for m in (1, 5, 11, 101):
            w = tuple(i % 2 for i in range(m + 1))
            R = list(to_rooks(w))
            self.assertEqual(update(R, (1, m)), m)
            self.assertEqual(R, list(range(1, m + 1)))
            self.assertIsNone(update(R, (1, 1)))
        a, b = [0, 0], [0, 0]
        self.assertEqual([update(a, I) for I in [(1, 2), (1, 1)]], [1, 2])
        self.assertEqual([update(b, I) for I in [(1, 1), (1, 2)]], [1, 1])
        self.assertEqual(a, b)

    def test_small_peaks(self):
        # Expand literal parenthesizations, both orders by ordered leaf counts.
        for m, n in [(5, 4), (8, 7), (9, 9)]:
            p = hallprice.cost(m, n, True)
            w = p["widths"]

            def expand(t, p=p, w=w):
                if t == 1:
                    yield w[1] + p["site_address"]
                    return
                for i in range(1, t):
                    for a, b in product(expand(i), expand(t - i)):
                        yield max(a, w[i] + b, w[i] + w[t - i] + w[t])

            self.assertEqual(min(expand(n)), p["peak"][0])
        F = past(54, "fanout")
        self.assertEqual(next(n for n, _, _, p, r, *_ in F if p[0] < r[0]), 165)
        self.assertEqual(next(n for n, _, _, p, r, *_ in F if r[2] < r[0]), 65)
        self.assertEqual(F[-1][4][-1], 55186)

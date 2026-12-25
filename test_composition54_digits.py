from collections import Counter
from functools import cache
from itertools import product
from math import comb
from unittest import TestCase

from composition.fiftyfour import _sender as se
from composition.fiftyfour.common import past
from composition.fiftyfour.visibility import first


class SenderTests(TestCase):
    def test_permutation_and_support(self):
        for i, p in se.relabel().items():
            base = se.trade(se.PROBE)

            def perm(m, p=p):
                return sum(1 << p[j] for j in range(6) if m >> j & 1)

            self.assertEqual(
                tuple(base[se.MESSAGES.index(perm(m))] for m in se.MESSAGES),
                tuple((1 if i > 0 else -1) * x for x in se.TRADES[abs(i) - 1]),
            )
        r = past(54, "bursts")
        self.assertEqual(list(r["empty"].values()), [104, 104])
        self.assertEqual(
            Counter((a, b, c) for _, a, b, c in r["separating"]).most_common()[-1][-1],
            2,
        )
        self.assertEqual(sum(r[2] for r in r["adjacent"]), 112)

    def test_joint(self):
        a = past(54, "shortclasses")
        self.assertEqual(
            [*a["first"], a["first_both"], a["same_physical"]], [9, 15, 18, 20]
        )
        for r, v in a["joint"].items():
            for s, x, y, z in v.values():
                w, rows, _ = se.channel(s)
                for word, t in zip((x, y, z), (0, 4, -4), strict=True):
                    c = dict(zip(se.MESSAGES, word, strict=True))
                    self.assertTrue(
                        all(len({c[m] for m in L}) == len(L) for L in rows.values())
                    )
                    self.assertEqual(
                        sum(
                            b
                            for m, b in zip(
                                se.MESSAGES, se.trade(se.PROBE), strict=True
                            )
                            if c[m] == "0"
                        ),
                        t,
                    )
                    if int(r):
                        self.assertEqual(
                            len({(q % int(r), c[i]) for i, q in w.items()}),
                            len({q % int(r) for q in w.values()}),
                        )

    def test_direct_prefix_splits(self):
        # Independent binary subdivision of the actual quotient, no use of
        # maximal independent classes or of tree shape generation.
        a = past(54, "prefixes")
        self.assertEqual(sum(a["ordered_colourings"].values()), 69595692)
        cases = set()
        for s, indices in a["by_schedule"].items():
            w, g = se.graph(s)
            for m in (5, 7, 9):
                j = indices[a["moduli"].index(m)]
                if j < 0 or (m, j) in cases:
                    continue
                graph = se.contract(g, [v % m for v in w])
                if len(graph) > 7:
                    continue
                cases.add((m, j))
                for amp in (0, 1, 2):
                    for cap in (2, 3, 4):
                        lo = 10**5
                        for z, sign in product(se.TRADES, (-1, 1)):
                            weights = [
                                sum(
                                    3 + amp * sign * k
                                    for i, k in enumerate(z)
                                    if t >> i & 1
                                )
                                for _, t in graph
                            ]
                            lo = min(lo, self.direct(graph, weights, cap))
                        pp = a["profiles"][j][1]
                        lines = [
                            3 * u - amp * c
                            for depth, L in pp
                            if depth <= cap
                            for _, u, c in L
                        ]
                        if lines:
                            self.assertEqual(lo, min(lines))
                        else:
                            self.assertGreaterEqual(lo, 10000)
        self.assertGreater(len(cases), 5)

    @staticmethod
    def direct(graph, weights, cap):
        @cache
        def price(mask, depth):
            if not any(mask >> i & 1 and mask & b for i, (b, _) in enumerate(graph)):
                return 0
            if depth == 0:
                return 10000
            cost = sum(v for i, v in enumerate(weights) if mask >> i & 1)
            part = (mask - 1) & mask
            best = 10000
            while part > mask // 2:
                best = min(
                    best, cost + price(part, depth - 1) + price(mask ^ part, depth - 1)
                )
                part = (part - 1) & mask
            return best

        return price((1 << len(graph)) - 1, cap)

    def test_moment(self):
        a = past(54, "visibility")
        self.assertEqual(
            sum(c for _, s, k, c in a["prediction"] if s and k == "loop"), 1216
        )
        self.assertEqual(sum(c for i, j, h, c in a["joint"] if i == j < h), 30)
        for s in ("01022313324", "01122303324"):
            w, _ = se.graph(s)
            for j, p in product((0, 5, 10), (2, 3, 5)):
                k = first(s, p, se.PAIRS[j])
                self.assertEqual(
                    next(
                        i
                        for i in range(k + 1)
                        if sum(
                            b * comb(x, i) for b, x in zip(se.TRADES[j], w, strict=True)
                        )
                        % p
                    ),
                    k,
                )

    def test_all_amplitudes(self):
        a = past(54, "hasse")
        self.assertEqual(a["digest"], past(54, "shortclasses")["digest"])
        self.assertEqual(a["best"]["all"][:3], [3, 27, [1, 9, 27]])
        s, codes, moments = a["actual"]
        self.assertEqual(moments, [[1, 19, -3], [3, 19, 1], [9, 16, 0], [27, 18, -3]])
        w, _ = se.graph(s)
        bank = [(x % 3, x // 9 % 3, x // 27 % 3) for x in w]
        for c, _ in codes:
            self.assertEqual(len(set(zip(bank, c, strict=True))), len(set(bank)))
        for j in range(-19, 20):
            costs = [
                sum(
                    (20 + j * z) * (1 + (v != "0"))
                    for v, z in zip(c, se.trade(se.PROBE), strict=True)
                )
                for c, _ in codes
            ]
            self.assertEqual(min(costs), min(600, 620 - 4 * abs(j)))

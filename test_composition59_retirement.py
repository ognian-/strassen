import json
import unittest
from itertools import combinations
from pathlib import Path

from composition.fiftyeight import choicesdelay as delay
from composition.fiftyeight.choicesoffset import compare, rank
from composition.fiftynine.retirement import chains


class Retire(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).parent / "artifacts/campaign59/retirement.json"
        cls.data = json.loads(path.read_text())

    def test_deadlines(self):
        for m, hist, charged, literal in self.data["groups"]:
            self.assertEqual(hist, [[2, 2 * m], [3, 4 * m]])
            self.assertEqual((charged, literal), (2 * m, 6 * m))
        for k in range(1, 5):
            C = [(4, -1, 4), (k, -1, 4), (-1, 4, -1), (-1, 4, 4)]
            D = [(4, -1, -1), (k, -1, 4), (-1, 4, 4), (-1, 4, 4)]
            self.assertEqual(chains(C, 4)[0], k == 4)
            self.assertEqual(chains(D, 4)[0], k >= 2)
        tests, ordered = self.data["profiles"]
        self.assertEqual(sum(r[-1] for r in tests), 250)
        self.assertEqual(ordered[1], 2)

    def test_ramps(self):
        for q, style, K, (r, proof) in self.data["ranks"]:
            kind = "cycle" if style == "triangle" else style
            self.assertEqual(K, [x[0] for x in delay.capacities(3, kind, q)])
            self.assertEqual(len(rank(proof["slopes"])), r)
            self.assertEqual(compare(K, proof["fees"], 997), proof["offsets"])
        for kind, slope, intercept in (("cycle", 8, 2), ("star", 12, 4)):
            points = delay.history(3, kind, 12, [1] * 145, 11)
            for b in range(1, 12):
                self.assertEqual(
                    1 + next(i for i, (l, h) in enumerate(points) if l >= 12 * b),
                    slope * b + intercept,
                )

    def test_ancestors(self):
        self.assertEqual(len(self.data["physical"]), 4)
        for i, keys, rows, capacities in self.data["physical"]:
            self.assertEqual(keys[:2], [6400, 6408])
            for held, losses in rows:
                self.assertEqual(losses[-1], len(held))
                for u, v in combinations(range(3), 2):
                    j = {(0, 1): 3, (0, 2): 4, (1, 2): 5}[u, v]
                    self.assertLessEqual(max(losses[u], losses[v]), losses[j])
                    self.assertLessEqual(losses[j], losses[u] + losses[v])
            for menu, sizes in capacities:
                self.assertEqual(sizes, sorted(sizes))
                self.assertEqual(sizes[-1], 3)
            self.assertEqual(
                {tuple(k): v for k, v in rows}[tuple(keys)][3:6], [2, 3, 2]
            )

    def test_stocks(self):
        rows = self.data["stocks"]
        self.assertEqual(len(rows), 37)
        for row in rows:
            for timing in ("hidden", "told"):
                for g in row[timing]:
                    H = g["minimal"]

                    def charged(z, H=H):
                        return any(k & z == k for k in H)

                    self.assertEqual(sum(charged(z) for z in range(2048)), g["count"])
                    self.assertEqual([charged(x) for x in (144, 640)], g["public"])
                    self.assertEqual(
                        set(g["seat_full"]),
                        {s for s, n, _ in g["seats"] if n == g["count"]},
                    )
                    self.assertEqual(
                        set(g["seat_pair"]),
                        {s for s, _, v in g["seats"] if v == g["public"]},
                    )
                    self.assertEqual(g["blind_full"], any(x.bit_count() > 1 for x in H))
                    self.assertEqual(
                        g["blind_pair"], g["public"] == [0, 0] and charged(144 | 640)
                    )
                    if not g["blind_full"]:
                        self.assertTrue(g["seat_full"])
        for i, counts in (
            (0, [1016, 800, 640, 512]),
            (6, [1536] * 4),
            (7, [64, 1992, 1904, 1904]),
        ):
            self.assertEqual(
                [v["count"] for k in ("hidden", "told") for v in rows[i][k]], counts
            )

    def test_three_lost(self):
        for i, k, states, capacities in self.data["physical"]:
            for menu, T in capacities:
                if 4 in menu or 6 in menu:
                    self.assertEqual(T, [0, 1, 2, 3])
                else:
                    self.assertEqual(T, [0, 2, 3, 3])
        cap = [0, 1, 2, 3]
        X = (0,) + (132,) * 10
        first = {}
        for t in range(1, 135):
            X = delay.update(X, cap, 12, 1)
            for b in range(1, 11):
                if X[b] == 14 * 12 * b:
                    first.setdefault(b, t)
        self.assertEqual(first, {i: 12 * i + 11 - int(i == 1) for i in range(1, 11)})

    def test_pulses(self):
        from fractions import Fraction
        from math import lcm

        from composition.fiftynine._retirement_turn import phase, prepare, trial

        for r, q in (
            (2, 3),
            (Fraction(5, 3), 8),
            (Fraction(13, 3), 11),
            (3, 1),
            (3, 3),
            (3, 4),
            (3, 8),
            (4, 5),
            (5, 5),
            (5, 6),
            (5, 12),
            (6, 7),
            (7, 8),
        ):
            x = trial(q, r=r)
            directions = []
            for j in [5 + i for i in range(q - 1)] + [100 + i for i in phase(q, r)[1]]:
                y = trial(q, {j}, r=r)
                self.assertEqual(sum(y), sum(x))
                d = [v - u for u, v in zip(x, y)]
                m = lcm(*(t.denominator for t in d))
                directions.append([int(m * t) for t in d])
            dim = 2 * q - 1 - q // (r + 1)
            for measured in (False, True):
                pivots = []
                for d in directions:
                    if measured:
                        d = [
                            sum(x * pow(i, j, 1009) for i, x in enumerate(d, 1))
                            for j in range(1, dim + 1)
                        ]
                    for i, u in pivots:
                        d = [(x * u[i] - z * d[i]) % 1009 for x, z in zip(d, u)]
                    pivots.append((next(i for i, v in enumerate(d) if v % 1009), d))
                self.assertEqual(len(pivots), dim)
        # Start from actual zeros in the smallest unresolved instance.
        # This small Q is specific to the test. The uniform proof uses Q>1000q.
        x, _n = prepare(3, 43)
        trial(3, Q=43, pre=x)

    def test_saturated(self):
        # A saturated step preserves the affine section up to integer shift.
        for r, q in ((3, 3), (5, 5), (7, 8)):
            K = [r * j // 2 for j in range(2 * q + 1)]
            Q = 1000
            for f in (780, 800, 820):
                tail = (21, 32, 14, 880 - f)
                self.assertEqual(sum(tail) + f, 947)
                base = compare(K, tail, Q)
                reply = compare(K, (f, *tail), Q)
                self.assertEqual(reply, [t + Q for t in base])
                self.assertEqual(sum(reply), q * (2 * Q + r * sum(tail)))

    def test_same_contrasts(self):
        from composition.fiftynine._retirement_turn import trial

        n, r = 36, 3
        d = n // (r + 1)

        def contrast(v):
            return tuple(b - a for a, b in zip(v, v[d:]))

        def counts(chosen):
            y = [0]
            for i in range(n - 1):
                y.append(y[-1] + (i in chosen))
            return contrast(y)

        answers = {counts(t) for t in combinations(range(n), r)}
        self.assertEqual(len(answers), 7140)
        x = trial(n, r=r)
        slacks = []
        for u, v in zip(x[::2], x[1::2]):
            k, a = divmod(u + v, 2)
            slacks.append(k + max(0, a - 1) - u)
        order = [t for j in range(d) for t in range(j, n, d)]
        w = [0] * n
        for t, z in zip(order, slacks, strict=True):
            w[t] = z
        z = contrast(w)
        U = [0] * d
        for i, k in enumerate(z):
            U.append(U[i] + k)
        for j in range(d):
            offset = min(U[j::d])
            self.assertEqual(w[j::d], [h - offset for h in U[j::d]])
        self.assertEqual(n - 1 + len(z), 62)

    def test_petersen(self):
        names = list(combinations(range(5), 2))
        edges = [
            (i, j)
            for i, j in combinations(range(10), 2)
            if not set(names[i]) & set(names[j])
        ]
        self.assertEqual(len(edges), 15)
        self.assertEqual(
            max(
                t.bit_count()
                for t in range(1024)
                if all((t >> i & t >> j) & 1 == 0 for i, j in edges)
            ),
            4,
        )
        K = [5 * j // 2 for j in range(13)]
        bill = [14, 27, 49, 9, 20, 7, 23]
        self.assertEqual(
            compare([2 * k for k in K], bill, 100),
            compare(K, [2 * b for b in bill], 100),
        )
        # A disjoint triangle and pentagon produce half-integral shifts
        # after dividing capacities by their independence deficit.
        from fractions import Fraction

        mixed = [3 * j // 2 + 5 * j // 2 for j in range(13)]
        self.assertEqual(mixed, [8 * (j // 2) + 3 * (j % 2) for j in range(13)])
        self.assertEqual(
            compare(mixed, bill, 100),
            compare([Fraction(k, 2) for k in mixed], [2 * b for b in bill], 100),
        )

    def test_labels(self):
        from collections import Counter
        from functools import cache
        from itertools import product

        @cache
        def labels(R):
            def free(x):
                return all(z & x != z for z in R)

            uncharged = [m for m in range(2048) if free(m)]
            paid = ((1 << 2048) - 1) ^ sum(1 << m for m in uncharged)
            maximal = [
                x
                for x in uncharged
                if all(not free(x | 1 << j) for j in range(11) if not x >> j & 1)
            ]
            return [
                paid | sum(1 << m for m in uncharged if m & ~x == 0) for x in maximal
            ]

        families = [
            tuple(tuple(a["minimal"]) for kind in ("hidden", "told") for a in r[kind])
            for r in self.data["stocks"]
        ]
        counts = [[len(labels(R)) for R in H] for H in families]
        self.assertEqual(
            [Counter(c) for c in zip(*counts, strict=True)],
            [
                {1: 22, 7: 5, 4: 4, 2: 4, 11: 1, 5: 1},
                {1: 23, 3: 6, 7: 5, 2: 2, 4: 1},
                {1: 29, 3: 7, 2: 1},
                {1: 29, 2: 7, 3: 1},
            ],
        )
        self.assertEqual(
            [
                sum(a["count"] for r in self.data["stocks"] for a in [r[kind][j]])
                for kind in ("hidden", "told")
                for j in (0, 1)
            ],
            [47472, 50336, 51504, 51632],
        )

        def minimal(W):
            small = []
            for x in sorted(set(W), key=int.bit_count):
                if not any(j & x == j for j in small):
                    small.append(x)
            return tuple(small)

        @cache
        def hit(needs):
            if not needs:
                return 0
            choices = needs[0]
            N = []
            while choices:
                z = choices & -choices
                choices -= z
                N.append(1 + hit(tuple(w for w in needs if not w & z)))
            return min(N)

        for H in set(families):
            boards = list(map(labels, H))
            cover = [a & b & c & d for a, b, c, d in product(*boards)]
            needs = minimal(
                sum(1 << j for j, v in enumerate(cover) if v >> s & 1)
                for s in range(2048)
            )
            self.assertEqual(hit(needs), max(map(len, boards)))

        # Delay disclosure of the stock too. Each column selects the
        # indexed maximal free set for one distinct nonconstant game.
        games = [
            labels(R)
            for R in sorted({R for H in families for R in H})
            if len(labels(R)) > 1
        ]
        self.assertEqual(
            list(map(len, games)), [3, 3, 2, 2, 2, 2, 3, 7, 11, 4, 2, 3, 2, 3, 4, 5]
        )
        messages = (
            "1201012102000001",
            "2201112252010112",
            "2210100373111112",
            "1200100363120001",
            "2200111041011234",
            "0011000673011112",
            "1200000593120223",
            "1200012100010223",
            "0110100433101230",
            "0100111410100001",
            "2200112222000200",
            "0000111011000001",
            "12010006a3121004",
            "22101116a3121234",
            "1200100333100220",
            "1210110483121223",
        )
        self.assertEqual(len(messages), 16)
        full = (1 << 2048) - 1
        served = 0
        for word in messages:
            accept = full
            for h, g in zip(word, games, strict=True):
                accept &= g[int(h, 16)]
            served |= accept
        self.assertEqual(served, full)
        witnesses = [
            112,
            140,
            200,
            392,
            600,
            808,
            840,
            992,
            1360,
            1504,
            1616,
            1760,
            1800,
            1840,
            1856,
            1952,
        ]
        self.assertEqual(len(witnesses), 16)
        for i, j in combinations(witnesses, 2):
            self.assertTrue(
                any(all(not ((x >> i) & (x >> j) & 1) for x in g) for g in games)
            )

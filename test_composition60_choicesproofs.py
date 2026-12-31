"""Small independent checks on the real cones, calibrated paths and price tests."""

import unittest
from fractions import Fraction
from itertools import permutations

from composition.fiftyseven import outwalk as o
from composition.fiftythree._serial import compose, graph, paired
from composition.sixty.choiceswalsh import strategies
from test_composition60_choices import panel


def lower(rows):
    unique = sorted({tuple(row) for row, n in rows if row[1] > 0 and n})
    return [
        x
        for x in unique
        if not any(
            x != y and all(a <= b for a, b in zip(y, x, strict=True)) for y in unique
        )
    ]


def score(lines, p):
    return min(r + p * n for n, r in lines)


class TestChoiceProofs(unittest.TestCase):
    def test_vertices(self):
        D = panel("cones")
        g3 = graph(3, True)
        g1 = graph(1, True)
        self.assertEqual(len(g3[0]), 1234)
        checks = {3: (1064, 24, 2), 0: (252, 7, 16), 1: (295, 19, 1), 2: (235, 13, 1)}
        for key, lines in D["cones"]:
            count, depth, roots = checks[key]
            self.assertEqual(
                (count - roots) // 2, sum(s.startswith("cut") for s in lines)
            )
            self.assertEqual(list(map(int, lines[-1].split()[2:4])), [count, depth])
            self.assertEqual(
                len([s for s in lines if s.startswith(("case", "slice"))]),
                16 if key == 0 else 1,
            )
            self.assertTrue(
                all(s.split()[0] in ("case", "slice", "cut") for s in lines)
            )
        examples, floors = D["witnesses"]
        (p, u, v, d), menu, shown, hidden, answers = examples[0]
        self.assertEqual((shown[-1], hidden[-1]), (410, 420))
        a, b, c, E = compose(g1, g3, (p, u, v), d)
        self.assertEqual([list(q) for q in a[2]], menu[2])
        self.assertEqual(list(b), shown)
        self.assertEqual(list(c), hidden)
        self.assertEqual([list(q) for q in E], answers)
        self.assertEqual(
            [q[-1] for p, q in floors], [[364, 364], [436, 436], [468, 440]]
        )
        # a nonintegral price, high-pair control
        G = paired(g3, (196, 247, 3), 191, 4)[-1]
        self.assertEqual(G, [(1197, 1392), (1260, 1232)])

    def test_tariffs(self):
        A = panel("walsh")
        self.assertEqual(strategies(), A["policies"])
        self.assertEqual(
            {tuple(r[3:7]) for r in A["carry"]},
            {(120, 96, 48, 7), (120, 48, 48, 8), (168, 144, 72, 9)},
        )
        labels = {}
        for u, mode, j, rows in A["scales"]:
            self.assertEqual(sum(f for x, f in rows), 16 if mode == "verified" else 256)
            labels.setdefault((u, mode), lower(rows))
            self.assertEqual(labels[u, mode], lower(rows))
        for unit, mode, j, bars, values in A["lower"]:
            self.assertEqual(len(values), 16 if mode == "verified" else 256)
            self.assertEqual(len(bars), 7)
            for i, (N, R) in enumerate(
                [(3, 0), (3, 1), (4, 0), (4, 1), (4, 1), (4, 1), (4, 2)]
            ):
                C = 1 if mode == "verified" else 2
                if unit:
                    lines = [(0, 4 * N - 1), (2 * C, 2 * N + 1)]
                elif mode == "exposed":
                    lines = [
                        (0, 10 * N - 1),
                        (1, 8 * N + 1 + 2 * R),
                        (2, 8 * N - 1),
                        (3, 8 * N - 3),
                        (4, 6 * N + 2),
                        (8, 4 * N + 1),
                    ]
                else:
                    lines = [
                        (0, 10 * N - 1),
                        (C, 8 * N - 1 + 2 * R),
                        (4 * C, 4 * N + 1),
                    ]
                got = [x[:2] for x in bars[i]]
                breaks = {Fraction(v[3]) * N for v in bars[i][1:]}
                breaks.update(
                    Fraction(r - t, k - n) for n, r in lines for k, t in lines if k > n
                )
                for p in {0, 99, *breaks}:
                    if p >= 0:
                        self.assertEqual(score(got, p), score(lines, p))
        self.assertEqual(
            labels[False, "verified"],
            [(0, 19, 10, 10), (1, 15, 8, 10), (2, 13, 8, 8), (4, 9, 4, 4)],
        )
        self.assertEqual(
            labels[False, "end"],
            [
                (0, 19, 10, 10),
                (1, 17, 10, 10),
                (1, 19, 9, 10),
                (2, 15, 8, 10),
                (3, 15, 8, 8),
                (4, 13, 8, 8),
                (5, 12, 8, 8),
                (6, 11, 6, 6),
                (8, 9, 4, 4),
            ],
        )
        self.assertEqual(
            labels[False, "exposed"],
            [
                (0, 19, 10, 10),
                (1, 17, 8, 10),
                (2, 15, 8, 8),
                (3, 13, 8, 8),
                (4, 14, 6, 6),
                (5, 12, 6, 6),
                (6, 11, 6, 6),
                (8, 9, 4, 4),
            ],
        )
        self.assertEqual(
            labels[True, "verified"], [(0, 7, 4, 4), (1, 7, 3, 4), (2, 5, 2, 2)]
        )
        self.assertEqual(labels[True, "end"], labels[True, "exposed"])
        self.assertEqual(
            labels[True, "end"],
            [(0, 7, 4, 4), (1, 6, 4, 4), (2, 6, 3, 4), (4, 5, 2, 2)],
        )

    def test_late_support(self):
        def supported(lines):
            # Lower envelopes by testing pairwise affine inequalities directly.
            good = set()
            for n, q in lines:
                lo = max([0] + [Fraction(q - v, j - n) for j, v in lines if j > n])
                hi = min([10000] + [Fraction(v - q, n - j) for j, v in lines if j < n])
                if lo < hi:
                    good.add(n)
            return good

        for n in range(4, 36):
            for r in range(n - 1):
                V = [(0, 10 * n - 1), (1, 8 * n - 1 + 2 * r), (4, 4 * n + 1)]
                E = [
                    (0, 10 * n - 1),
                    (1, 8 * n + 1 + 2 * r),
                    (2, 8 * n - 1),
                    (3, 8 * n - 3),
                    (4, 6 * n + 2),
                    (8, 4 * n + 1),
                ]
                self.assertEqual(
                    supported(V), {0, 4} | ({1} if 4 * r < n + 1 else set())
                )
                d = n - 2 - 2 * r
                self.assertEqual(
                    supported(E),
                    {0, 4, 8} | ({1} if d >= 2 else {1, 2} if d == 1 else {2}),
                )

    def test_single_interiors(self):
        A = panel("stops")
        self.assertEqual([len(v["rows"]) for j, s, v in A["anchors"]], [12, 12, 10])
        self.assertEqual(len(A["calibrated"]), 34)
        for j, k, h, r in A["calibrated"]:
            self.assertEqual((r[1][1], r[2][1]), (k > 0, k < 0))
        P, pairs, (paid, _), _ = o.jobs()
        for j, t, v in A["short"]:
            core = v["rows"][0][0][t : t + 6]
            red = {pairs[q][2]: set(pairs[q][:2]) for q in core if q > 0}
            blue = {pairs[-q][2]: set(pairs[-q][:2]) for q in core if q < 0}
            self.assertEqual(set(red), set(blue))
            self.assertEqual(len(red), 3)
            for x, y in permutations(red, 2):
                self.assertEqual(len(red[x] & blue[y]), 1)
                self.assertFalse(red[x] & blue[x])
            self.assertEqual(sum(abs(a) > 310 for a in core), 2)
        for j, S, v in A["anchors"]:
            self.assertEqual(
                [k for k, q in enumerate(v["price"]) if q[2][2] == 1], [3, 4, 6, 7]
            )
            self.assertEqual(v["wanted"], [2, 2])
            for w, signs, full in v["rows"]:
                self.assertEqual(len(w), 10)
                row = [
                    o.decode(pairs, paid[j][0], e)
                    for e in w + [-q for q in reversed(w)]
                ]
                prog = paid[:j] + row + paid[j:]
                self.assertFalse(o.s.ledger(prog))
                slots = o.s.history(*P, prog)["slots"]
                self.assertEqual(slots[j], slots[j + 10])
                self.assertEqual(slots[j], slots[j + 20])

    def test_contact_roles(self):
        (initial, _, calls), pairs, (_, source), _ = o.jobs()
        old = {x for _, _, *t in source for x in t}
        self.assertEqual(len(old), 129)
        physical = set(initial) | {x for _, *w in calls for x in w}
        groups = {}
        for i in range(311, 631):
            row = pairs[i]
            (external,) = set(row) - old
            groups.setdefault(external, []).append(external == row[-1])
        self.assertEqual(set(groups) & physical, {2164243})
        self.assertEqual(len(groups), 93)
        self.assertEqual(groups.pop(2164243), [False, False])
        self.assertEqual(
            [
                sum(w.count(b) * (w.count(b) - 1) for w in groups.values())
                for b in (True, False)
            ],
            [72, 596],
        )

    def test_stock(self):
        A = panel("stock")
        self.assertEqual(A["classes"], [628, 5591])
        paid = A["paid"]
        self.assertEqual(len(paid["end"]), 31)
        self.assertEqual([z[0] for z in paid["reverse"]], list(range(129, -1, -1)))
        self.assertEqual(len(paid["conflicts"]), 1)
        self.assertEqual([v for q, v in paid["prices"]], [1520] * 4)
        for x, y in zip(*paid["names"], strict=True):
            o.s.axis(*x)
            o.s.axis(*y)
        for i, rows in A["gates"]:
            if i == 2:
                self.assertEqual(rows[0][0], "ceiling")
                continue
            self.assertEqual(rows[-1], ["paired", 0, 0])
            self.assertEqual(rows[-2][-1], 1)
            self.assertEqual(rows[0][1], 214025 if i == 1 else 448144)
        linked = panel("linked")
        self.assertEqual(linked["counts"][:3], [158, 628, 5591])
        self.assertEqual(sum(q[-1] for q in linked["counts"][-1]), linked["counts"][4])

    def test_same_inventory(self):
        from collections import Counter
        from itertools import combinations

        from composition.fiftyseven._outstock import combine

        rows = panel("bound")["roots"]
        all_counts = Counter(tuple(r[4]) for r in rows)
        self.assertEqual(Counter(all_counts.values()), {1: 100, 3: 1})
        repeat = [r for r in rows if all_counts[tuple(r[4])] == 3]
        self.assertEqual(
            [(i, n, d) for i, n, b, z, x, (d,), p, v in repeat],
            [(63739, 23, 3282608), (132356, 31, 2868793), (137714, 35, 2871097)],
        )
        for _, n, b, z, *_ in repeat:
            self.assertEqual(n + z, b)
        H = set(repeat[0][4])
        S = o.s
        u = 3282608
        self.assertEqual(H & {u, 2868793, 2871097}, {u})
        columns = set(map(S.column, H - {u}))
        protected = set(o.params()[0][1])
        valid = []
        for i in range(3):

            def replace(j, i=i):
                return (
                    (u & (S.NEG - 1) & ~(127 << (7 * i)))
                    | ((j % 81) << (7 * i))
                    | ((j // 81) << 21)
                )

            for j, k in combinations(range(len(S.F)), 2):
                r, t = replace(j), replace(k)
                if (
                    combine(r, t, 1) == u
                    and not {r, t} & protected
                    and S.column(r) != S.column(t)
                    and not {S.column(r), S.column(t)} & columns
                ):
                    valid.append(tuple(sorted([r, t])))
        self.assertEqual(len(valid), 45)
        self.assertIn((1185418, 3282562), valid)

    def test_same_live_different_charge(self):
        D = panel("debt")
        B = {k: (z, h, d) for k, n, s, z, h, d, _, _ in panel("bound")["roots"]}
        for k, r, h, d, layers, w in D["roots"]:
            self.assertEqual(B[k], (r, h, d))
            self.assertEqual([x[0] for x in layers], list(range(len(layers))))
        paid, a, b, early = D["roots"]
        self.assertEqual(paid[4][-1][0], 5)
        self.assertEqual(a[4][:8], b[4][:8])
        self.assertEqual([t[1] for t in a[4][:8]], [1, 1, 42, 14, 589, 40, 1540, 212])
        self.assertEqual(early[4][-1][-2:], [0, 1])
        self.assertEqual(early[4][-1][0], 7)
        for t, price, count in [(a, 8, 35), (b, 14, 37)]:
            self.assertEqual(t[4][-1][-2:], [1, 0])
            first, final = t[5]
            self.assertEqual(first[:3], [0, 8, 5])
            self.assertEqual(final[:3], [1, price, 6])
            self.assertEqual((t[1] + price + 8) // 2, count)
            self.assertTrue(2871097 in first[3] and 2868793 not in first[3])
        first, final = a[5]
        rival = b[5][0]
        self.assertEqual(first[3], rival[3])
        self.assertEqual(first[-1], rival[-1])
        self.assertEqual(first[4], [2871097])
        self.assertEqual(rival[4], [2868793])
        self.assertEqual(final[-1], first[-1] + [[1, 2871097, 770361, 2867257]])

    def test_prices(self):
        d = panel("bound")
        self.assertEqual(len(d["roots"]), 103)
        self.assertEqual(d["tail"], 7)
        self.assertEqual([r[0] for r in d["control"]], [5, 6])
        self.assertEqual(len(d["cuts"][1][2]), 44)
        self.assertEqual(sum(t == -1 for i, t, b in d["cuts"][1][2]), 16)
        self.assertEqual(len(d["cuts"][2][2]), 16)
        for key, m, b, z, live, debt, price, count in d["roots"]:
            self.assertEqual((price + 8) // 2, count)
            self.assertGreaterEqual(price, z)
            self.assertEqual(len(live), len(set(map(o.s.column, live))))
            self.assertTrue(len(debt) + len(live) <= 33)


if __name__ == "__main__":
    unittest.main()

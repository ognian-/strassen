"""Cross-check XLIII records without external data or sibling checkouts."""

from collections import Counter
from fractions import Fraction as F
from functools import reduce
from itertools import combinations
from math import comb, prod
from operator import or_, xor
import unittest

from composition.campaign43 import ARCHIVE, PANELS, render, run
from composition.fortythree.common import get, past


def data(name):
    return get(name, ARCHIVE)


class Campaign43(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(set(PANELS), {p.stem for p in ARCHIVE.glob("*.json")})
        for name in PANELS:
            self.assertEqual(
                (ARCHIVE / (name + ".json")).read_text(),
                render(data(name)) + "\n",
                name,
            )

    def test_transversals(self):
        result = run("wires", {})
        self.assertEqual(render(result), render(data("wires")))
        for row, count in zip(
            result, [105 + 280, 105 + 280, prod(range(1, 16, 2))], strict=True
        ):
            self.assertFalse(row["left"])
            self.assertEqual(sum(row["covered"].values()), count)
        # Reconstruct a four-index row via signed permutation determinants.
        from itertools import permutations
        from composition.fortythree.wires import pairs

        for coords in combinations(range(5), 4):
            for i, j in combinations(coords, 2):
                k, lst = [x for x in coords if x not in (i, j)]
                sign = (-1) ** (coords.index(i) + coords.index(j) - 1)
                terms = [p for p in permutations(coords) if p[:2] == (i, j)]
                self.assertIn((i, j), pairs)
                self.assertEqual(
                    [(-1) ** sum(a > b for a, b in combinations(p, 2)) for p in terms],
                    [sign, -sign],
                )

    def test_intervals(self):
        z = data("harmonics")
        self.assertFalse(z["missing"])
        hist = Counter(n.bit_length() - 1 for a, b, r, n, m in z["roots"])
        self.assertEqual(hist, {15: 10, 16: 40, 17: 30, 18: 36})
        for a, b, r, n, m in z["roots"]:
            self.assertEqual(m, 1)
            self.assertEqual(n & (n - 1), 0)
        intervals = list(zip(z["roots"], z["maxima"], strict=True))
        self.assertEqual(len(set(z["maxima"])), 30)
        for (a, b, r, n, m), top in intervals:
            self.assertFalse(r & ~top)
            self.assertEqual(1 << (top ^ r).bit_count(), n)
            self.assertEqual((r | a | b).bit_count(), 6)
            self.assertEqual(
                sum(not (r & ~v) for (x, y, *_), v in intervals if (a, b) == (x, y)), 1
            )
        for k, r in enumerate(z["widths"]):
            d = k - 6
            count = sum(n * comb(i, d) for i, n in hist.items()) if d >= 0 else 0
            self.assertEqual(
                r, [count, count * d, count * d * (d - 1) // 2, 0, 0, hist[d], 0]
            )

    def test_physical(self):
        from composition.fortythree.compiler import alternatives, c
        from composition.thirtyeight.compiler import model
        from composition.fortythree.transports import peak

        base = next(iter(c.schedules()))[2]
        panel = data("compiler")
        maps = data("transports")
        self.assertEqual(len(panel), 21)
        self.assertEqual(len(maps["maps"]), 144)
        for name, count, ren in maps["maps"]:
            self.assertEqual(len(set(dict(ren).values())), 63)
            self.assertEqual(count, 38)
        for (key, t), (edit, records), layers in zip(
            alternatives(base), panel, maps["peaks"], strict=True
        ):
            self.assertEqual(edit, key)
            self.assertEqual(peak(t), layers)
            ops, full, _, uses = model(t, 0)
            for cap, log, bans in records:
                n, _, bill, _, _, proof = log[-1]
                if not proof:
                    self.assertGreaterEqual(bill, 999)
                    self.assertFalse(bans)
                    continue

                def check(ban, support, first, steps):
                    left, out = full, first
                    opened = paid = out.bit_count()
                    self.assertEqual(len(steps), 48)
                    self.assertEqual(support, reduce(or_, (s for i, s in steps), first))
                    self.assertFalse(ban & support)

                    def live():
                        return sum(
                            x
                            for x, u in uses.items()
                            if x & left == 0 and u & (left | 1)
                        )

                    active = live()
                    self.assertFalse(out & ~active)
                    for i, m in steps:
                        self.assertTrue(left >> i & 1)
                        self.assertFalse(left & ops[i])
                        out &= ~ops[i]
                        self.assertLessEqual((active & ~out).bit_count(), cap)
                        left ^= 1 << i
                        active = live()
                        self.assertLessEqual(active.bit_count(), 17)
                        self.assertFalse(m & ~active)
                        self.assertLessEqual((active & ~m).bit_count(), cap)
                        opened += (m & ~out).bit_count()
                        paid += m.bit_count()
                        out = m
                    self.assertEqual((opened, paid, left), (n, bill, 0))

                check(0, *proof)
                self.assertEqual(len(bans[-1]), 2)
                for ban, _, mask, start, body in bans[:-1]:
                    ids = [1 << j for j in range(1, 67) if mask >> j & 1]
                    decode = [
                        sum(x for j, x in enumerate(ids) if v >> j & 1)
                        for v in range(1 << len(ids))
                    ]
                    steps = [
                        (int(body[k : k + 2], 16), decode[int(body[k + 2 : k + 5], 16)])
                        for k in range(0, len(body), 5)
                    ]
                    check(ban, mask, start, steps)
        for i in [0, 1]:
            self.assertEqual(
                min((p[i][1][-1][2], e) for e, p in panel), ([58, 27][i], [60, 61, 40])
            )

    def test_ban_lower_bounds(self):
        try:
            from pysat.solvers import Solver
            from pysat.card import CardEnc
        except ImportError:
            self.skipTest("optional python-sat")
        for edit, rows in data("compiler"):
            for cap, log, bans in rows:
                if not bans:
                    continue
                stop = bans[-1][0]
                masks = [log[-1][-1][0]] + [t[2] for t in bans[:-1]]
                self.assertTrue(all(stop & m for m in masks))
                with Solver(
                    name="cadical195",
                    bootstrap_with=CardEnc.atmost(
                        list(range(1, 67)), stop.bit_count() - 1
                    ).clauses,
                ) as solver:
                    for m in masks:
                        solver.add_clause([i for i in range(1, 67) if m >> i & 1])
                    self.assertFalse(solver.solve())

    def test_menus(self):
        for z in data("residual")[::2]:
            target = (1 << len(z["collisions"])) - 1
            by = dict(z["counts"])
            self.assertEqual(reduce(or_, (by[k] for k in z["selected"])), target)
            self.assertTrue(
                all(reduce(or_, r) != target for r in combinations(set(by.values()), 3))
            )
            self.assertEqual(len(z["selected"]), 4)
            self.assertEqual(z["decisions"][-2][-1], min(t[-1] for t in z["decisions"]))
            for name, bill, checks, path, total, wrong, loss in z["decisions"]:
                self.assertEqual(sorted(path), list(range(19, 67)))
                self.assertGreaterEqual(bill, z["optimum"])
                self.assertLessEqual(checks, total)

    def test_geometric_envelopes(self):
        for _, mask, price, _, _, cells in data("jets"):
            ids = [tuple(t) for fan, g in cells for t in g]
            self.assertEqual(sorted(ids), list(combinations(range(46), 2)))
            for fan, g in cells:
                self.assertEqual(min(sum(p) for p, _ in fan), price)
                for p, poly in fan:
                    for x in poly:

                        def cost(q):
                            return sum(u * v for u, v in zip(x, q))

                        self.assertTrue(all(cost(p) <= cost(q) for q, _ in fan))
        self.assertEqual(len(data("witness")["faces"]), 20)
        w = data("witness")
        self.assertEqual(len(w["edges"]), 20)
        for j, r, intervals in w["edges"]:
            for e, (lo, hi) in enumerate(intervals):
                self.assertLess(F(lo), F(hi))
                for x in [F(lo), F(hi)]:

                    def price(t):
                        return t[0] + x * t[1] + t[3] + e * t[4]

                    self.assertEqual(
                        price(r), min(price(t) for t, *_ in w["panels"][j][3])
                    )
        for n, b, c, cells in w["panels"]:
            for form, plan, rank, corner, touched, vertices in cells:
                self.assertEqual(
                    touched, any(F(x) in (0, 1) for v in vertices for x in v)
                )
                self.assertTrue(touched)
        for q in data("links")[:2]:
            forced, direct = q[-1]
            self.assertEqual(forced[3], [780, 9880])
            self.assertEqual(forced[4:], direct[4:])
        self.assertTrue(
            all(t[2][0][1] < t[3][0][0] for t in data("diameter")["extensions"])
        )

    def test_replays(self):
        for name in (
            "knots",
            "transport",
            "packing",
            "digits",
            "fold",
            "phase",
            "rotations",
            "wires",
        ):
            with self.subTest(name=name):
                self.assertEqual(render(run(name, {})), render(data(name)))
        for words, bills, seq, log in data("digits"):
            self.assertEqual(set(words), {i for i in range(64) if i.bit_count() == 3})
            self.assertEqual(len(seq), 10)
        from itertools import product

        for (u, v), (_, cores, n, w) in zip(
            product(*get("parity")["equations"]), data("transport"), strict=True
        ):
            for t in cores:
                self.assertEqual(reduce(xor, ((u + v)[i][0] for i in t)), 0)
                self.assertTrue(all((u + v)[i][1] for i in t))
                self.assertEqual(len(t) % 2, 1)

    def test_prices(self):
        for row, expected in zip(data("tariffs"), [306, 284], strict=True):
            self.assertEqual(row[-1][-1][0], 22)
            self.assertEqual(min(k for k, t in row[-1][-1][5] if t), expected)
        for _, _, x, y in data("paths"):
            self.assertEqual([x[0], y[0]], [1253, 1237])
        p = data("phase")
        a, b, c = [max(t[1] for t in r[2]) for r in p["results"][3:]]
        self.assertEqual(b, c)
        self.assertEqual(a - b, 482 * p["unit"])
        self.assertEqual(sum(t[7] for t in data("marks")), 32)
        for k, delay, rent, cap, answer in data("resets"):
            self.assertEqual(delay, int(answer is None))
        z = data("separator")
        self.assertLess(F(z["new"]), F(data("fox")["price"]))
        self.assertEqual(z["points"][-1][3], 36)
        for _, _, _, (p, r), _ in data("insurance"):
            self.assertTrue(0 < p[1] < p[0] and 0 < p[2] < p[0])
            self.assertLess(F(r), F(data("fox")["price"]))
        for p in data("pins").values():
            self.assertFalse(any(p["overlaps"]))
            self.assertEqual(
                p["schedule"][:83], [t[0] for t in past(41, "readers")["plan"]]
            )
            for q, codes in p["schedules"]:
                self.assertEqual(len(set(map(tuple, codes))), 5)
                self.assertEqual(
                    codes, [[int(x in tree) for x in q] for _, tree, _ in p["trees"]]
                )

    def test_codes_and_routes(self):
        for q, common, cap, _, cases in data("codes"):
            self.assertEqual(min(k[0] + k[2] for k, n, t in cases), 166 - common)
            for key, _, (words, logs) in cases:
                for i, j, dist, paid, adaptive in logs:
                    V = [
                        "".join(x for t, x in enumerate(w) if t not in (i, j))
                        for w in words
                    ]

                    def charge(keys):
                        return sum(
                            (n + 1) // 2
                            for n in Counter((k, s) for k, s, v in set(keys)).values()
                        )

                    def bill(when):
                        return charge((when(w), w[when(w)], w[: when(w)]) for w in V)

                    cost, d, rule = adaptive
                    self.assertEqual(
                        cost, bill(lambda w: d) + bill(lambda w: dict(rule)[w[d]])
                    )
                    self.assertLessEqual(cost, paid[0])
        for p, total, repair, terms, gap in data("crossing")["prices"]:
            self.assertEqual(
                repair,
                sum(
                    abs(v) * (1 + abs(p.index(j // 4) - p.index(j % 4)))
                    for j, v in enumerate(gap)
                ),
            )
            for j, r in enumerate(gap):
                self.assertEqual(
                    r + sum(x[j // 4] * y[j % 4] for x, y in terms),
                    (-1) ** ((j // 4 & j % 4).bit_count()),
                )

    def test_quotients(self):
        from composition.twentyeight import double as d

        panel = data("eleventh")
        counts = Counter()
        for (_, _, terms, _, best), tests in zip(
            panel["walks"], panel["quotients"], strict=True
        ):
            self.assertEqual(best[0], 15)
            for axis, i, j, v, n, m, (length, move) in tests:
                self.assertEqual(terms[i][axis] ^ terms[j][axis], v)
                projected = []
                for t in terms:
                    w = t[:]
                    if w[axis] & (v & -v):
                        w[axis] ^= v
                    if w[axis]:
                        projected.append(w)
                start = d.completion(projected, [])
                self.assertEqual((len(projected), len(start)), (n, m))
                if move:
                    start = d.completion(
                        next(z for t, z in d.exchange(start) if list(t) == move), []
                    )
                self.assertEqual(d.tensor(start), d.tensor(projected))
                self.assertEqual(len(start), length)
                counts[n, m, length] += 1
        self.assertEqual(
            counts,
            {(15, 15, 15): 60, (14, 14, 14): 15, (15, 14, 14): 2, (15, 15, 14): 1},
        )

    def test_held(self):
        forced = [set(row[2]) for row in data("minor")]
        self.assertEqual(list(map(len, forced)), [1311, 1304])
        self.assertLess(forced[1], forced[0])
        for _, _, _, v, (k, d, lengths), best, *_ in data("cohorts"):
            self.assertEqual(k, best[0])
            self.assertLessEqual(sum(1 << (d - x) for x in lengths), 1 << d)
            self.assertEqual(max(x + y for x, y in zip(lengths, v)), k)
        self.assertTrue(all(not t[-1] for t in data("policies")["budgets"]))
        self.assertEqual(data("rival")[-1][3], [[], []])
        self.assertEqual(sum(len(s) for s in data("nine").values()), 7488)
        self.assertEqual(len(data("eleventh")["coverage"]["survivors"]), 1514)
        self.assertEqual(sum(t[4] - t[5] for t in data("quotes")), 38)
        self.assertTrue(all(t[5] == t[6][0] for t in data("quotes")))


if __name__ == "__main__":
    unittest.main()

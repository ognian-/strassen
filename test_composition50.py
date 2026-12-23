"""Cross-check Campaign L with saved inputs, small independent enumerations and exact arithmetic."""

import json
import unittest
from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import cache
from itertools import combinations, pairwise, product
from math import comb
from random import Random

from composition.campaign50 import ARCHIVE, PANELS, run
from composition.fifty.common import old
from composition.fifty.growth import copies
from composition.fortynine.shapes import HOSTS, restrict
from test_composition49 import target, tensor


def saved(k):
    return json.loads((ARCHIVE / (k + ".json")).read_text())


@cache
def descendants(S):
    """All reachable multisets, with the original presentation included."""
    reachable = {S}
    for i, a in enumerate(S):
        for j in range(i):
            b = S[j]
            if sum(x == y for x, y in zip(a, b)) < 2:
                continue
            R = list(S)
            R.pop(i)
            R.pop(j)
            if a != b:
                R.append(tuple((x if x == y else x ^ y) for x, y in zip(a, b)))
            reachable.update(descendants(tuple(sorted(R))))
    return frozenset(reachable)


def prices(sh, T, d, h, x, y):
    costs = []
    for i, j, z, w in ((d, h, x, y), (h, d, y, x)):
        sub, U = restrict(sh, T, i, z)
        all_first = descendants(U)
        best = min(map(len, all_first))
        costs.append(
            min(
                len(QQ)
                for t in all_first
                if len(t) == best
                for QQ in descendants(restrict(sub, t, j, w)[1])
            )
        )
    return costs + [min(map(len, descendants(restrict(sub, U, j, w)[1])))]


class Campaign50(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(len(PANELS), 55)
        self.assertEqual(set(PANELS), {p.stem for p in ARCHIVE.glob("*.json")})
        for panel in PANELS:
            self.assertTrue(saved(panel), panel)

    def test_eager_prices(self):
        for _, _, rows in saved("coupling")["stacks"]:
            for _, p, _, _, score, T, U in rows:
                self.assertEqual(p, [[40]] * 3)
                self.assertEqual(tensor((4, 3, 4), T), target((4, 3, 4)))
                self.assertEqual(tensor((4, 2, 3), U), target((4, 2, 3)))
                self.assertEqual(
                    prices((4, 3, 4), tuple(map(tuple, T)), 1, 2, (4, 4), (8, 8)), score
                )
        self.assertEqual(score, [29, 28, 27])

    def test_components_and_copies(self):
        T = tuple(map(tuple, saved("coupling")["stacks"][1][2][0][5]))
        self.assertEqual(T[28], (2048, 2056, 52428))
        for n in (1, 2, 4):
            S = copies(T, n)
            self.assertEqual(tensor((4 * n, 3, 4), S), target((4 * n, 3, 4)))
            for d, q in [(1, 4), (2, 8)]:
                self.assertEqual(
                    restrict((4 * n, 3, 4), S, d, (q, q)),
                    restrict((4 * n, 3, 4), copies(T, n, False), d, (q, q)),
                )

        # Every term must be reachable by a nonzero contraction in one direction.
        def adjacent(sh, d, u, v):
            m, k, h = sh[d], sh[(d + 1) % 3], sh[d - 1]
            return any(
                sum(
                    (u[d] >> (i * k + j) & 1) * (v[d - 1] >> (l * m + i) & 1)
                    for i in range(m)
                )
                % 2
                for j, l in product(range(k), range(h))
            )

        cases = [((4, 3, 4), T[:28] + T[29:]), ((16, 3, 4), S)]
        for *_, terms, _end in saved("coupling")["stacks"][1][2]:
            for axis, q, raw, reduced in [(1, 4, 35, 34), (2, 8, 37, 35)]:
                shape, cut = restrict((4, 3, 4), tuple(map(tuple, terms)), axis, (q, q))
                self.assertEqual(len(cut), raw)
                children = descendants(cut)
                self.assertEqual(min(map(len, children)), reduced)
                opt = [u for u in children if len(u) == reduced]
                self.assertEqual(len(opt), 1)
                cases.extend([(shape, cut), (shape, opt[0])])
        for s, Q1 in cases:
            for d in range(3):
                left = set(Q1)
                self.assertEqual(len(left), len(Q1))
                todo = [left.pop()]
                for u in todo:
                    new = {
                        v for v in left if adjacent(s, d, u, v) or adjacent(s, d, v, u)
                    }
                    todo.extend(new)
                    left -= new
                self.assertFalse(left)

    def test_smaller_rectangle(self):
        rows = saved("minors")
        self.assertEqual(
            sum(n for _, L in rows for _, _, t, _ in L for k, n in t), 15664
        )
        T = HOSTS[2, 2, 5]
        for t, score in [
            (T, [9, 9, 8]),
            (tuple(T[j] for j in (3, 4, 8, 11, 14)), [3, 3, 2]),
        ]:
            self.assertEqual(prices((2, 2, 5), t, 0, 2, (3, 1), (5, 12)), score)
        self.assertEqual(saved("growth")["small"]["tried"], [[4, 120, 0], [5, 560, 1]])

    def test_live_outputs(self):
        for row in saved("matrix"):
            for n, _, data in row:
                for k, (peak, W, _) in enumerate(data, 1):
                    first = {
                        v: min(i for i, t in enumerate(W) if t >> v & 1)
                        for v in range(12)
                    }
                    last = {
                        v: max(i for i, t in enumerate(W) if t >> v & 1)
                        for v in range(12)
                    }
                    self.assertEqual(n, len(W))
                    self.assertEqual(
                        max(
                            sum(first[v] < i <= last[v] for v in first)
                            + min(k - i % k, n - i)
                            for i in range(n)
                        ),
                        peak,
                    )
                    self.assertEqual(peak, k + 4)

    def test_pair_gauges(self):
        # Direct evaluation, independent non-unit gains on each oriented pair.
        rng = Random(519)
        for _ in range(100):
            a, b, c, d, e, f, g, h = [rng.randrange(-5, 6) for i in range(8)]
            i, j = rng.sample(range(7), 2)
            A, B = Q(-3, 4), Q(5, 2)
            u, v = a + i * b, d - i * c
            U, V = e + j * f, h - j * g
            X, Y = u - B * U, A * v + V
            shared = X * Y / (i - j)
            self.assertEqual(
                shared + (b - X / (i - j)) * (Y - (i - j) * g) - A * b * v + B * U * g,
                a * g + b * h,
            )
            # Reverse output uses exactly the same common product.
            self.assertEqual(
                shared / (A * B)
                + (f - X / (B * (i - j))) * (Y / A + (i - j) * c)
                - f * V / A
                + u * c / B,
                e * c + f * d,
            )
        for (a, b, c), k, _, n, _, _, beta, *_ in saved("extensions")["rows"]:
            self.assertEqual(n, a * b * c - comb(k, 2))
            self.assertEqual(beta, (a - 1) * (b - 1) * (c - 1))

    def test_greedy_with_gaps(self):
        from composition.fifty.intervals import schedule
        from composition.fifty.spells import assign

        rng = Random(503)
        for _ in range(250):
            dp = {0: 0}
            L = []
            rise = last = 0
            for j in range(9):
                A = {1 << i for i in range(6) if rng.randrange(3)}
                n = rng.randrange(len(A) + 1)
                L.append((n, A))
                dp = {
                    m: min(c + (m & ~u).bit_count() for u, c in dp.items())
                    for m in map(sum, combinations(A, n))
                }
                rise += max(0, n - last)
                last = n
            val, path = schedule(L)
            self.assertEqual(val, min(dp.values()))
            self.assertEqual(assign(L)[0] is not None, val == rise)
            for m, (n, A) in zip(path, L):
                self.assertEqual(m.bit_count(), n)
                self.assertFalse(m & ~sum(A))
        self.assertEqual(sum(n for x, n in saved("intervals")["small"]), 160000)

    def test_shared_move_and_memory(self):
        t = saved("eml")
        self.assertEqual(t["limit"][:2], [3, [27, 30, 44]])
        self.assertEqual(len(t["words"]), 6)
        for w, (pair, mark, vals, *paths) in t["words"]:
            self.assertIn(20, mark)
            self.assertEqual(vals, [17] * 2)
            for initial, m, q in zip(t["start"][0], pair, paths):
                self.assertEqual(initial - sum(1 << j for j in w), m)
                self.assertEqual(m, sum(1 << j for j in q))

    def test_small_digits(self):
        rows = [r for r in saved("digits") if r[3]]
        self.assertEqual([x[1] for x in rows], [11, 12])
        for fixed, n, _, s, r in rows:
            hist = defaultdict(set)
            for p in combinations(range(6), 3):
                x = sum(1 << i for i in p)
                for J in combinations(range(n), n - 2):
                    hist[tuple(s[i] in p for i in J)].add(x)
            pairs = Counter(tuple(sorted(v)) for v in hist.values() if len(v) > 1)
            self.assertEqual(max(map(len, hist.values())), 2)
            self.assertEqual(pairs, {tuple(q): v for q, v in r[1]})
            self.assertEqual(bool(fixed), bool(r[2]))
            for k in r[2]:
                self.assertTrue(all((x ^ y) >> k & 1 for x, y in pairs))

    def test_routes(self):
        for j, s, base, new in saved("menus")["motion"]:
            self.assertEqual(base[:2], [3, 6])
            self.assertEqual(new[:2], [2, 4])
            for row in (base, new):
                edges = set()
                for pair in row[2:]:
                    self.assertEqual(pair[0][-1], pair[1][-1])
                    for p in pair:
                        for a, b in pairwise(p):
                            self.assertEqual((a ^ b).bit_count(), 1)
                            self.assertNotIn((min(a, b), max(a, b)), edges)
                            edges.add((min(a, b), max(a, b)))
                self.assertEqual(len(edges), row[1])
        self.assertEqual(saved("transport")[1], [])
        self.assertEqual([r[2] for r in saved("menus")["regrets"]], [12, 60, 72])

    def test_wires(self):
        centres = saved("centres")
        self.assertEqual(
            [sum(n for _, n in t["special"]) for t in centres], [46, 15, 3]
        )
        self.assertTrue(all(x[2] > 3 and x[1] > x[3] for x in centres[0]["two"]))
        self.assertTrue(all(x[1] == [5] * 6 for x in centres[2]["two"]))
        for row in saved("wires"):
            self.assertEqual(row["left"], 0)
            self.assertEqual(
                sum(row["covered"].values()), 385 if row["weight"] == 44 else 2027025
            )
        for h, d, n, det, ranks in saved("certificates")["centres"]:
            self.assertNotEqual(Q(det), 0)
            self.assertEqual((n, ranks), ((d + 1) * h, [h] * d))
        self.assertEqual(run("halves", {}), [tuple(t) for t in saved("halves")])

    def test_witness_masks(self):
        z = old("banks")
        C = [z["proof"][i][2] for i in saved("directions")["core"]]
        self.assertEqual(len(C), 5)
        self.assertTrue(
            all(
                (a & b) == 0
                for j, a in enumerate(C)
                if j in (2, 4)
                for k, b in enumerate(C)
                if j != k
            )
        )
        self.assertEqual(C[0] & C[1] & C[3], 0)
        b = saved("banks")
        self.assertEqual(len(b["chosen"]), 11)
        m = sum(1 << i for i in b["chosen"])
        self.assertTrue(
            all((m & s).bit_count() >= 3 for i, v, s in z["proof"] + b["extra"])
        )
        self.assertEqual(saved("certificates")["bank"]["deleted"], 110)
        self.assertEqual(saved("certificates")["bank"]["tested"], 58905)

    def test_exact_fox_family(self):
        d = saved("fox")
        rows = old("fox")["remaining"]
        mask = int(d["mask"], 16)
        winners = {tuple(sorted(t)) for i, t in enumerate(rows) if mask >> i & 1}
        core = {4, 15, 23, 26}
        self.assertEqual(
            winners,
            {
                tuple(sorted(core.union(t)))
                for t in combinations(sorted(set(range(36)) - core), 3)
            },
        )
        self.assertEqual(
            (len(rows) - sum(t[-1] for t in d["reject"]), mask.bit_count()),
            (4960, 4960),
        )
        self.assertEqual(d["upper"], [10])

    def test_common_clock_step(self):
        from composition.fifty.common import past
        from composition.forty.clocks import instances
        from composition.fortytwo.common import get as control

        jobs = [
            job
            for job, ref in zip(instances(), control("clocks"), strict=True)
            if sum(map(Q, ref[-1][0][:2]))
        ]
        rows = past(48, "clocks")
        count = Counter()
        for job, r, entry in zip(jobs, rows, saved("clocks"), strict=True):
            i, j, k, t, f, *_ = r
            self.assertEqual([i, j, k], list(job[:3]))
            self.assertEqual(entry[:3], [i, j, k])
            a, b = entry[-1]
            self.assertEqual(
                (a[0], a[1], a[2:], b[2:]), ("0", b[0], [False, True], [True, False])
            )
            self.assertGreater(Q(b[1]), Q(9, 10))
            self.assertEqual(entry[4], Q(b[1]) > 1)
            T = Q(t)
            for h in (5, 6):

                def score(s, h=h, T=T, f=f, job=job):
                    u = s * T.denominator
                    v = T.numerator * 10 ** (h + 1) + (10 - s) * T.denominator
                    d = T.denominator * 10 ** (h + 1)
                    self.assertLessEqual(u + v, d)
                    values = sorted(
                        abs(a * d + (b if f else c) * u + (c if f else b) * v)
                        for a, b, c in job[3][0]
                    )
                    return Q(values[-5], values[-1])

                count[h] += int(score(9) < score(0))
        self.assertEqual(count, {5: 130, 6: 134})

    def test_charts(self):
        from math import gcd

        for m, n, q, bad, _ in saved("charts")["sheets"]:
            self.assertEqual(q, m * n // gcd(m, n))
            self.assertEqual(bad, m * n - q)
        for d, difference, minimum in saved("charts")["clocks"]:
            n = d + 2
            weights = [(-1) ** i * comb(n - 1, i) for i in range(n)]
            moment = [
                sum(v * Q(i + 1, n) ** j for i, v in enumerate(weights))
                for j in range(n)
            ]
            self.assertFalse(any(moment[:-1]))
            self.assertGreater(Q(minimum), 0)
            self.assertEqual(
                Q(difference),
                moment[-1] ** 2 / (2 * n * n * max(map(abs, weights)) ** 2),
            )
        for a, m, n, shared, mean in saved("charts")["area"]:
            self.assertEqual(Q(shared) > Q(mean), bool(m * n))

    def test_faulty_reader(self):
        from composition.fortyeight.recovery import compatibility

        for h, probes, d, leaves, tree in saved("recovery"):
            self.assertEqual((d, leaves), (0, 47))

            def follow(t, remaining, budget, probes=probes, h=h):
                if not t:
                    self.assertTrue(
                        all(c[sum(1 << j for j in remaining)] for c in compatibility(h))
                    )
                    return
                self.assertGreater(budget, 0)
                p, kids = t
                self.assertIn(p, probes)
                self.assertEqual(len(kids), 3)
                for answer, kid in enumerate(kids):
                    state = {
                        j: k + (answer != (p >> j & 1)) for j, k in remaining.items()
                    }
                    follow(kid, {j: k for j, k in state.items() if k <= 1}, budget - 1)

            follow(tree, {j: 0 for j in range(6) if (h | 32) >> j & 1}, 5)

    def test_regret_and_tariffs(self):
        log = saved("policies")
        for period, fee, bill, steps in log["policy"]:
            self.assertEqual((period, len(steps)), (3, 24))
            self.assertEqual(bill, log["fixed"] - sum(x[2] for x in steps))
            self.assertEqual(sum(r[3] for r in steps), 328 + 13 * fee)
        for i, pair in log["fit"]:
            for t, values in enumerate(pair):
                for j, q in enumerate(values):
                    v = log["scores"][str(4 + j)][t]
                    self.assertEqual(Q(q), Q(max(v) - v[i], max(v) - min(v)))
        self.assertEqual(
            Counter(
                (a is not None, b is not None) for _, a, b in saved("menus")["codes"]
            ),
            {(True, True): 18, (False, True): 4, (False, False): 14},
        )
        self.assertEqual(
            {q[0] - p[0] for *_, p, q in saved("menus")["wait"]}, {3, 4, 5, 6}
        )

    def test_operation_frontiers(self):
        for _, (n, rows) in saved("links"):
            self.assertEqual((n, len(rows)), (5112, 12))
            for a, b in zip(rows[::2], rows[1::2], strict=True):
                self.assertEqual(a[:2], b[:2])
                self.assertEqual([x[:2] for x in a[-1]], [x[:2] for x in b[-1]])
                for x, y in pairwise(a[-1]):
                    self.assertLess(x[0], y[0])
                    self.assertGreater(x[1], y[1])
        for case in saved("priority"):
            self.assertEqual(Counter(t[1] for t in case[-1]), {382: 49, 183: 7, 181: 7})

    def test_frozen_records(self):
        d = saved("cohorts")
        self.assertEqual(len(d["trees"]["fresh"]), 32)
        self.assertTrue(all(t[-1] == 0 for t in d["trees"]["fresh"]))
        self.assertGreaterEqual(min(t[-1] for t in d["trees"]["original"]), 3)
        for _, totals, rows in d["fallback"]:
            self.assertEqual(
                totals, [sum(s) for s in zip(*(row[1:] for row in rows), strict=True)]
            )
        ledger = saved("continuation")
        self.assertEqual([t[:3] for t in ledger[:81]], [[i, 0, 240] for i in range(81)])
        self.assertEqual(ledger[81:], [[81, None], [82, None]])
        self.assertTrue(all(t[4] is None for t in ledger[:81]))
        self.assertEqual(
            next(t[0] for t in ledger[:81] if t[5][1] != ledger[0][5][1]), 12
        )

    def test_census(self):
        self.assertEqual(
            Counter(r[2] for r in saved("jones")["first"]), {0: 3332, 1: 1008}
        )
        self.assertEqual(saved("jones")["hits"], [])
        self.assertEqual({tuple(r[6]) for r in saved("rotations")}, {(1, 2)})
        self.assertEqual(saved("stores")[3:5], [6291072, [[0, 1, 2, 3], [1, 2, 3]]])
        self.assertEqual(len(saved("versions")), 40)
        self.assertEqual(saved("exchange")["results"], old("exchange")["results"])
        self.assertEqual([r[2] for r in saved("witness")], [[766], [766]])

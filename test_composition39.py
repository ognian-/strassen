"""Independent checks for XXXIX from committed evidence, without external worktrees."""

import unittest
from itertools import combinations
from fractions import Fraction as F
from collections import Counter
from composition.campaign39 import ARCHIVE, PANELS, render, run
from composition.thirtynine.common import get, past


def data(name):
    return get(name, ARCHIVE)


class Campaign39(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(set(PANELS), {p.stem for p in ARCHIVE.glob("*.json")})
        for panel in PANELS:
            self.assertEqual(
                (ARCHIVE / (panel + ".json")).read_text(),
                render(data(panel)) + "\n",
                panel,
            )

    def test_automata(self):
        from composition.shared_fold import BITS, ORDERS

        cells = past(24, "dispatch")["cells"]
        z = data("fold")

        def legal(v):
            for row in cells:
                g = iter(v)
                mask = row[next(g)]
                for x in g:
                    mask &= row[x]
                self.assertTrue(mask)

        q = z["join"]
        self.assertEqual(len(q["changed"]), 19)
        self.assertEqual(len(q["table"]), 229)
        for t in q["outputs"]:
            legal(t)
        for order, init in zip(ORDERS, q["initial"], strict=True):
            state = set(zip(init, range(512), strict=True))
            for letters in ([order[0]], [order[1]], BITS, BITS, []):
                self.assertTrue(all(v in q["outputs"][i] for i, v in state))
                state = {
                    (q["table"][i][BITS.index(e)], v | e)
                    for i, v in state
                    for e in letters
                }
        for q, first, n in zip(
            [z["common"], *z["oriented"]],
            [[2, 256], [2], [256]],
            [249, 232, 232],
            strict=True,
        ):
            groups = list(map(set, q["groups"]))
            self.assertEqual(len(groups), n)
            self.assertEqual(set.union(*groups), set(range(512)))
            self.assertEqual(len(set(q["private"])), n)
            allowed = [
                0,
                *first,
                *[258 | a | b | c for a in BITS for b in BITS for c in BITS],
            ]
            for x, y in combinations(q["private"], 2):
                self.assertTrue(
                    any(not row[x | m] & row[y | m] for m in allowed for row in cells)
                )
            for block, transitions in zip(groups, q["table"], strict=True):
                legal(block)
                for k, letter in enumerate(BITS):
                    mask = letter if letter in first else 258 | letter
                    self.assertLessEqual(
                        {v | mask for v in block}, groups[transitions[k]]
                    )

    def test_libraries(self):
        z = data("transport")
        self.assertEqual(z["others"]["front"][0][:2], [36, 261])
        self.assertEqual(z["omissions"][0][1][0], 9)
        for forbidden, record in z["omissions"]:
            if not record:
                continue
            n, mask, seq, addr = record
            total = 0
            x, y = divmod(addr, len(z["variants"][1]))
            codes = z["variants"][0][x] + z["variants"][1][y]
            for (m, a, b), (keep, t) in zip(codes, seq, strict=True):
                total |= a | b | t
                self.assertIn(keep, [0, a, b, a ^ b])
            self.assertEqual(mask, total)
            self.assertFalse(mask & forbidden)
            self.assertEqual(n, mask.bit_count())

    def test_cut_replay(self):
        from composition.thirtyeight.compiler import c, model

        rows = data("compiler")
        self.assertEqual(len(rows), 144)
        for (_, _, plan), (tag, j, _) in zip(c.schedules(), rows, strict=True):
            ops, full, _, uses = model(plan, 0)
            for cap, (nodes, cost, first, path) in zip(
                [14, 15], rows[j][2], strict=True
            ):
                c.replay(plan, [i for i, m in path])
                left, out = full, first
                paid = total = out.bit_count()
                high = 0

                def live():
                    return sum(
                        x for x, u in uses.items() if x & left == 0 and u & (left | 1)
                    )

                for i, m in path:
                    self.assertTrue(left >> i & 1)
                    out &= ~ops[i]
                    self.assertLessEqual((live() & ~out).bit_count(), cap)
                    left ^= 1 << i
                    self.assertFalse(out & ~m or m & ~live())
                    self.assertLessEqual((live() & ~m).bit_count(), cap)
                    total += (m ^ out).bit_count()
                    out = m
                    paid += m.bit_count()
                    high = max(high, m.bit_count())
                self.assertEqual((left, high, total), (0, 17 - cap, 17 - cap))
                for x in plan["outputs"]:
                    out &= ~(1 << abs(x))
                    paid += out.bit_count()
                self.assertEqual((out, paid), (0, cost))
                if cap == 15:
                    self.assertEqual(cost, 46)

    def test_copy(self):
        g = data("geometry")
        self.assertIn([21, 2], g["interior"])
        for t in g["tests"]:
            self.assertLess(t["defects"][1], 1e-10)
            for tri, lock, logs in t["trials"]:
                self.assertTrue(logs)
                for u, v, sign, value, price in logs:
                    p = [0] + price
                    self.assertAlmostEqual(value, p[u] - p[v])
                    for s in range(1, len(p)):
                        if s.bit_count() <= 2 + int(tri):
                            self.assertAlmostEqual(p[s], t["tour"][s - 1])
                        for r in range(s, len(p)):
                            self.assertLessEqual(p[s], p[s | r] + 1e-9)
                            if s & r:
                                self.assertLessEqual(
                                    p[s & r] + p[s | r], p[s] + p[r] + 1e-9
                                )
                    for a, b in t["inside"]:
                        self.assertAlmostEqual(p[a], p[b])
                    if lock:
                        self.assertAlmostEqual(p[15], t["width"])
        self.assertGreater(g["tests"][-1]["defects"][-1], 0.00023)

    def test_fronts(self):
        z = data("wires")
        h = Counter(
            (k, bool(p))
            for A, g in z
            for k, t, cases in g
            for u, ids, d, n, r, p in cases
            if len(ids) == 1
        )
        self.assertEqual(h, {(0, True): 2704, (1, False): 1584})
        x = data("cohorts")
        for row in x:
            b, _, labels = row["prefix"]
            self.assertLessEqual(sum(F(1, 2**length) for i, length, z in labels), 1)
            for (_, length, u), (_, m, v) in combinations(labels, 2):
                self.assertNotEqual(u, v >> (m - length))
        self.assertEqual([r["fixed"][:2] for r in x], [[21, 30], [21, 8]])
        t = data("delay")
        self.assertEqual(t[-1][0], 49480)
        for (e, x, r, *_), (j, y, s, *_) in zip(t, t[1:]):
            self.assertLess(x * r ** (j - 1), y * s ** (j - 1))
            self.assertGreaterEqual(x * r**j, y * s**j)
        for n, H, cap, results in data("spacing"):
            h = F(H, 2)
            for j, r in enumerate(results):
                if not r:
                    continue
                q, v, strict, *_ = r
                self.assertLessEqual(sum(v), 2 * cap)
                self.assertGreater(sum(strict), 2 * cap)
                self.assertEqual(
                    F(q),
                    max(
                        [F(h - v[0], 2 * v[0]), h / v[0], F(0)][j],
                        *((a + h) / (b - a) for a, b in zip(v, v[1:])),
                    ),
                )

    def test_replays(self):
        for p in ("cohorts", "knots", "faces", "fold"):
            self.assertEqual(render(run(p, {})), render(data(p)), p)

    def test_readers(self):
        from composition.thirtyseven.readers import packs

        plan = data("readers")["plan"]
        self.assertEqual(len(plan), 81)
        owners = [
            (k, set(v[:-1])) for k, (_, g) in enumerate(packs()["packs"]) for _, v in g
        ]
        seen = set()
        for i, (x, ids, tests) in enumerate(plan):
            current = {j for j, (k, g) in enumerate(owners) if x in g} - seen
            self.assertEqual(set(ids), current)
            seen.update(ids)
            self.assertLessEqual(i + 1 + len(tests), 81)
            self.assertEqual(len(ids) - 1, len(tests))
            for u, y in zip(ids, tests):
                self.assertEqual([j for j, (_, g) in enumerate(owners) if y in g], [u])
        self.assertEqual({k for j, (k, g) in enumerate(owners) if j not in seen}, {0})
        self.assertEqual(sum(len(ids) == 3 for x, ids, t in plan), 18)
        self.assertFalse(data("reader_bound")["cheaper"])

    def test_scaled_rows(self):
        from composition.thirtynine.certificate import verify

        z = data("certificate")
        self.assertEqual(verify(z["dual"], z["scale"]), 18 * z["scale"])
        self.assertEqual(verify([0] * len(z["dual"]), z["scale"]), 0)
        self.assertEqual(data("reader_bound")["counts"], [2, 61, 18])
        self.assertEqual(data("relax")["bound"], 18)

    def test_prices(self):
        z = data("chiral")
        self.assertEqual(z["binary"], z["free"])
        for e, f, curve in get("chiral")["binary"] + z["binary"]:
            cuts = {F(v[0]) for v in curve}
            if not f:
                cuts.update([F(9), 16 + F(1, e + 1)])
            for p in sorted(cuts):
                values = [a + b * p for x, a, b in curve if F(x) <= p]
                if len(values) > 1 and p in {F(x) for x, a, b in curve}:
                    self.assertEqual(values[-1], values[-2])
                if not f:
                    self.assertEqual(
                        values[-1],
                        min((2 * e + 1) * p, 9 * e + (e + 1) * p, 25 * e + 17),
                    )
        for t in data("clocks"):
            self.assertLessEqual(F(t[6]), F(t[5]))
            self.assertTrue(0 <= F(t[7]) <= 1)

    def test_geometric_controls(self):
        z = data("killing")
        self.assertEqual(
            [r[2:4] for r in z["clocks"][::2]], [["1/2", "3/4"], ["1/2", "5/8"]]
        )
        self.assertEqual(len(z["tiny"]), 20)
        for a, b, c, u, v, loss, _, _ in z["updates"]:
            self.assertEqual(F(loss) == 0, a * F(v) == b * F(u))
        for trials, (n, failed, local, bad, sample) in data("links"):
            self.assertEqual((failed, bad, sample), (0, 0, None))
            for g in trials:
                if g:
                    self.assertEqual((g[0][0], g[0][1], g[2][0]), (g[1][1], g[1][0], 2))
        x = [
            (w[2], q[2] if q else None)
            for group in data("exterior")
            for j, e, w, q in group
        ]
        self.assertEqual(Counter(x), {(5, 6): 64, (4, None): 32})

    def test_frontiers(self):
        for _, _, b, stages in data("exchange"):
            for n, _, _, _, front in stages[-2:]:
                self.assertTrue(all(v[0] <= b[0] for v in front))
                for u, v in zip(front, front[1:]):
                    self.assertTrue(u[1] < v[1] and u[2] > v[2])
                for cap, cost, length, u, v in front:
                    self.assertEqual(u[-1][: n + 1], v[-1][: n + 1])
                    self.assertEqual(
                        [cap, cost, length], [max(u[0], v[0]), u[0] + v[0], u[1] + v[1]]
                    )
        for t in data("digits"):
            self.assertTrue(all(n == len(t["hits"]) for j, c, n in t["layouts"]))
            self.assertEqual(t["witness"], [t["hits"]] * 2)
        self.assertEqual(
            sum(v[1] for t in data("joins") for v in t[-1]), 10933894471500
        )
        for t in data("joins"):
            self.assertEqual(len(t[-1]), 3)
        self.assertEqual(
            sum(all(v[-1][0] == 2 for v in t[-1]) for t in data("rival")), 8
        )

    def test_bill_replay(self):
        from composition.thirtythree.recovery import earlier, r

        panel = earlier("recovery")
        for z, base, A, B, costs in data("recovery"):
            for bits, plans in enumerate([A, B], 1):
                self.assertEqual(min(p[0] for p in plans if p), costs[bits - 1])
                for d, plan in enumerate(plans):
                    if not plan:
                        continue
                    bill, first, branches = plan
                    masks = Counter()
                    for t in range(6):
                        if not z >> t & 1:
                            continue
                        for x, (batch, ask, mapping) in enumerate(branches):
                            self.assertEqual(2 + bits + len(batch), bill)
                            clean = sum(
                                ((u >> t) & 1) << i for i, u in enumerate(batch)
                            )
                            choices = [(clean, 0)]
                            for i in range(len(batch)):
                                choices.extend(
                                    [
                                        (clean ^ (1 << i), 1),
                                        (
                                            (clean & ~(1 << i))
                                            | (1 << (i + len(batch))),
                                            1,
                                        ),
                                    ]
                                )
                            for w, k in choices:
                                paid = k + (x != (first >> t & 1))
                                if paid > 1:
                                    continue
                                sym = dict(mapping)[w]
                                for y in range(3):
                                    if paid + (y != (ask[sym] >> t & 1)) <= 1:
                                        masks[d, x, sym, y] |= 1 << t
                                        masks[1 - d, x, w, sym, y] |= 1 << t
                    for key, v in masks.items():
                        k = key[0]
                        self.assertLessEqual(
                            r.bill(v, k)[0][0],
                            panel["panels"][k]["cases"][z - 1]["target"],
                        )

    def test_exact_overlap(self):
        from composition.killing_pilot import four_points, root
        from composition.thirtynine.overlap import incidences
        from itertools import product

        ctrl = four_points()
        inside = incidences(ctrl["sites"])
        self.assertIn([21, 2], inside)
        self.assertIn([37, 8], inside)
        D = {(i, j): (F(lo), F(hi)) for i, j, lo, hi in ctrl["distances"]}
        (a, A), (b, B), (c, C), (d, _) = [
            D[k] for k in [(0, 1), (1, 2), (0, 2), (1, 3)]
        ]
        x = (a * a + c * c - B * B) / (2 * C)
        X = (A * A + C * C - b * b) / (2 * c)
        self.assertTrue(0 < x < X < c)
        self.assertGreater(
            root(x * x + (d / 2) ** 2) + root((c - X) ** 2 + (d / 2) ** 2),
            F(84046, 100000),
        )
        rows = data("overlap")
        self.assertEqual(
            [(t["n"], t["side"]) for t in rows], list(product([4, 5, 6], [1, -1]))
        )
        for t in rows:
            n = t["n"]
            pairs = list(map(tuple, t["pairs"]))
            price = [None] + [list(map(F, r)) for r in t["coefficients"]]
            self.assertEqual(len(price), 1 << n)

            def interval(v):
                return [
                    sum(x * D[e][side ^ (x < 0)] for x, e in zip(v, pairs, strict=True))
                    for side in [0, 1]
                ]

            def slack(a, b, c=0, d=0):
                return [
                    price[a][i]
                    - price[b][i]
                    + (price[c][i] if c else 0)
                    - (price[d][i] if d else 0)
                    for i in range(len(pairs))
                ]

            for i in range(1, len(price)):
                if i.bit_count() <= 3:
                    swap = [0, 3, 2, 1, 5, 4]
                    q = [0] * len(pairs)
                    for x, y in combinations([j for j in range(n) if i >> j & 1], 2):
                        v = min((x, y), tuple(sorted((swap[x], swap[y]))))
                        q[pairs.index(v)] += F(1, 2) if i.bit_count() == 3 else F(1)
                    self.assertEqual(price[i], q)
                for s, e in inside:
                    if i & s == s and e < len(price):
                        self.assertEqual(price[i], price[i | e])
                for j in range(1, i):
                    if i & j == j:
                        self.assertGreaterEqual(interval(slack(i, j))[0], 0)
                    elif i & j:
                        self.assertGreaterEqual(
                            interval(slack(i, i & j, j, i | j))[0], 0
                        )
            bound = price[14]
            if t["side"] < 0:
                bound = slack(7, 5, 13)
            elif n == 6:
                bound = [x + y for x, y in zip(slack(7, 21, 13, 37), price[49])]
                self.assertGreater(F(t["gap"][0]), F(13142816, 10**9))
                self.assertLess(F(t["price"][1]), F(811, 1000))
            self.assertEqual(bound, price[15])
            self.assertEqual(interval(bound), list(map(F, t["price"])))

    def test_seven_inputs(self):
        from composition.thirtythree.disclosure import signals
        from composition.thirtynine._price import pricing
        from collections import defaultdict
        from math import comb

        panel = data("harmonics")
        self.assertEqual(
            panel["examined"], comb(36, 7) * (1 + 21 * 4 + 105 * 8 + 105 * 16)
        )
        self.assertEqual(panel["cuts"], get("harmonics")["cuts"])
        for cut in panel["cuts"]:
            self.assertEqual(len({x for e in cut for x in e}), 14)
            self.assertEqual(len(set(map(tuple, cut))), 91)

        def verify(g, *_):
            W = Counter(x for x, a, b in g)
            A = sorted(W)
            pos = {x: i for i, x in enumerate(A)}
            full = (1 << len(A)) - 1
            by = defaultdict(int)
            for x, a, b in g:
                by[a, b] |= 1 << pos[x]
            col = {
                j: sum(((x >> j) & 1) << i for i, x in enumerate(A)) for j in range(64)
            }
            laws = {}
            price = pricing(A, W)
            best = [
                min(row[j][0] for _, _, R in panel["supports"] for row in R)
                for j in range(2)
            ]
            self.assertEqual(best, [74257, 74257])
            self.assertEqual([panel["screened"], panel["passed"]], [1982, 1982])
            for S, n, rows in panel["supports"]:
                self.assertEqual(len(S), 7)
                self.assertEqual(len(rows), n)
                for first, second, terms, cert in rows:
                    self.assertEqual(S, sorted({x for t in terms for x in t}))
                    self.assertLessEqual(sum(len(t) == 2 for t in terms), 2)
                    key = tuple(sorted(map(tuple, terms)))
                    self.assertNotIn(key, laws)
                    laws[key] = (first, second)
                    v = 0
                    for t in terms:
                        v ^= col[t[0]] & col[t[-1]]
                    for mask, (w, _, colors) in zip([v, v ^ full], cert, strict=True):
                        c = dict(colors)
                        self.assertLessEqual(len(set(c.values())), w)
                        self.assertLessEqual(w, 13)
                        self.assertTrue(
                            all(c[a] != c[b] for (a, b), m in by.items() if mask & m)
                        )
                    if (
                        first[0] == best[0]
                        or second[0] == best[1]
                        or len(laws) % 125 == 0
                    ):
                        self.assertEqual(first, list(price(v, S)))
                        self.assertEqual(second, list(price(v, sorted(set(S) | {10}))))
            self.assertEqual(len(laws), 1948)
            self.assertEqual(len(data("seventh")["answers"]), len(laws))
            for p, q, s, t, _ in data("seventh")["answers"]:
                key = tuple(sorted([(x,) for x in s] + list(map(tuple, t))))
                self.assertEqual(laws[key], (p, q))
            self.check_kernel(col, by, full, panel["cuts"])

        signals(verify)

    def check_kernel(self, col, by, full, cuts):
        # Compare the native filter against all degree-two polynomials on
        # the winning seven columns. Extra matches are allowed by design.
        from composition.thirtynine.harmonics import screen

        support = [11, 13, 17, 18, 34, 36, 38]
        total, filtered = screen({j: col[j] for j in support}, by, cuts)
        actual = {(s, max(a, b), min(a, b)) for s, a, b in filtered}
        examined = accepted = 0
        pairs = list(combinations(support, 2))
        constraints = [[by[tuple(e)] for e in row] for row in cuts]
        for count in range(3):
            for terms in combinations(pairs, count):
                optional = sorted({x for t in terms for x in t})
                forced = set(support) - set(optional)
                mask = 0
                for a, b in terms:
                    mask ^= col[a] & col[b]
                for i in forced:
                    mask ^= col[i]
                for bits in range(1 << len(optional)):
                    examined += 1
                    v = mask
                    singles = sum(1 << j for j in forced)
                    for j, k in enumerate(optional):
                        if bits >> j & 1:
                            singles |= 1 << k
                            v ^= col[k]
                    if any(
                        all(m & q for m in r)
                        for q in (v, v ^ full)
                        for r in constraints
                    ):
                        continue
                    accepted += 1
                    products = sorted(
                        ((1 << i) | (1 << j) for i, j in terms), reverse=True
                    )
                    self.assertIn((singles, *(products + [0] * (2 - count))), actual)
        self.assertEqual(examined, total)
        self.assertGreater(accepted, 0)

    def test_parents(self):
        prices = {
            frozenset(map(tuple, s)): x[0]
            for k, n, v in get("harmonics")["supports"]
            for x, y, s, c in v
        }
        extras = Counter()
        usage = Counter()
        penalty = []
        saved = 0
        for k, n, v in data("harmonics")["supports"]:
            for p, q, terms, _ in v:
                S = frozenset(map(tuple, terms))
                (t,) = [t for t in S if len(t) == 1 and S - {t} in prices]
                usage[S - {t}] += 1
                extras[t] += 1
                penalty.append(p[0] - prices[S - {t}])
                saved += p[0] > q[0]
        self.assertEqual(set(prices), set(usage))
        self.assertEqual(Counter(usage.values()), {15: 10, 16: 40, 17: 30, 18: 36})
        self.assertEqual(
            (len(extras), sum(n == 116 for n in extras.values())), (18, 11)
        )
        self.assertEqual((min(penalty), saved), (186, 282))

    def test_closed_boxes(self):
        r = data("jones")["results"]
        self.assertEqual([t["edit"] for t in r], [0, 1, 2, 4, 6, 7])
        self.assertTrue(
            all(not (t["unresolved"] or t["work"][-1] or t["counts"]) for t in r)
        )
        self.assertEqual(sum(t["work"][5] for t in r), 757473592)
        sig = [u for i, u in data("signatures")]
        self.assertEqual(
            [sum(v) for v in zip(*sig)], [243883, 22908, 0, 70177, 196614, 6530]
        )

    def test_checkpoints(self):
        from collections import defaultdict

        def replay(q, common, price, cost, plan, group, prefix=False):
            dates = {x: (d, e) for x, d, e in plan}
            words = [w for _, w in group]
            self.assertEqual(len(words), 9)
            if common:
                self.assertEqual(len(set(map(len, words))), 1)
            self.assertEqual(sum(f for f, w in group), cost)
            slots = defaultdict(set)
            for fee, w in group:
                self.assertLess(max(w), q)
                self.assertLessEqual(fee, 15)
                self.assertEqual(
                    fee, sum(1 + x + abs(x - y) for x, y in zip(w, [0] + w)) + w[-1]
                )
                d, e = dates[w[0]]
                if prefix:
                    e = next(z for k, z in e if w[: d + 1] == k)
                self.assertTrue(0 < d < e < len(w))
                for t in (d, e):
                    slots[t, w[t]].add(tuple(w[:t]))
            self.assertEqual(
                cost + sum((len(v) + 1) // 2 for v in slots.values()), price
            )
            for a, b in combinations(words, 2):
                for i in range(-1, min(len(a), len(b))):
                    self.assertGreaterEqual(
                        sum(x != y for j, (x, y) in enumerate(zip(a, b)) if i != j), 3
                    )

        for q, common, cap, n, price, plan, cost, group, _ in data("codes"):
            if q == 2:
                self.assertIsNone(price)
                continue
            replay(q, common, price, cost, plan[0], group)
            total, (_, d, e), fee, selection = plan[1]
            self.assertEqual(total, 140 + common)
            self.assertEqual(price, 140)
            replay(q, common, total, fee, [[x, d, e] for x in range(q)], selection)
        for q, common, fixed, price, cost, plan, group in data("calendar"):
            self.assertEqual(price, 140 + common)
            self.assertEqual(len({t[fixed] for t in plan}), 1)
            replay(q, common, price, cost, plan, group)
        for q, common, fixed, price, cost, plan, group in data("prefix"):
            if fixed:
                self.assertEqual(len({t[1] for t in plan}), 1)
            replay(q, common, price, cost, plan, group, True)

    def test_motion(self):
        panel = data("motion")
        self.assertEqual(render(run("motion", {})), render(panel))
        self.assertEqual(len(panel["steps"]), 11)

        def interval(s):
            return tuple(map(F, s.strip("[]").split(",")))

        for m, i, primitive, simpson, distance, length, projection in panel["steps"]:
            u, v = interval(primitive)
            x, y = interval(simpson)
            self.assertTrue(x <= u <= v <= y)
            self.assertTrue(interval(distance)[1] < interval(length)[0])
            self.assertTrue(interval(length)[1] < interval(projection)[0])
        for mode, objective, n, gap, length, steps in panel["routes"]:
            self.assertEqual(n, [8, 3][mode])
            self.assertEqual(n, sum(t[0] for t in steps))
            self.assertLess(interval(gap)[1], interval(length)[0])

    def test_renewals(self):
        from composition.thirtynine.marks import m
        from itertools import product

        _, games = m.m.prepare()
        game = games[14]
        states, bit, _ = game[0]
        rows = data("marks")
        keys = {(skip, life, f, rent) for skip, life, h, r, f, rent, z, w in rows}
        self.assertEqual(
            keys, set(product([1, 2, 4, 8, 0], [1, 2], range(1, 5), [-1, 0]))
        )
        self.assertEqual(len(rows), len(keys))
        bills = {(s, span, f, t): z for s, span, _, _, f, t, z, _ in rows}
        for s, f, t in product([0, 1, 2, 4, 8], range(1, 5), [-1, 0]):
            self.assertEqual(
                bills[s, 1, f, t] - bills[s, 2, f, t],
                int(s == 0 or (s in (2, 4) and f >= 2)),
            )
            for span in (1, 2):
                self.assertEqual(bills[s, span, f, t], bills[s, span, f, 0])
        for skip, life, h, r, f, rent, z, w in rows:
            self.assertGreater(z, 0)
            self.assertEqual(z, m.replay(game, h, f, w, 2, rent, life + 1, r)[0])
            it = iter(w)

            def follow(pool, level):
                x = next(it)
                if x == -2:
                    follow(pool, level)
                    follow(pool, level)
                elif x:
                    mask = x // 4
                    self.assertTrue(skip >> level & 1 or mask & (bit >> 1))
                    pieces = {}
                    for i in pool:
                        pieces.setdefault((mask & states[i]).bit_count(), []).append(i)
                    for key in sorted(pieces):
                        follow(pieces[key], level + 1)

            follow(range(len(states)), 0)
            self.assertIsNone(next(it, None))
            if not skip and f == 1:
                self.assertEqual(z, 20 - life)

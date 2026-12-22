"""Independent checks for XL from committed evidence, without external worktrees."""

import unittest
from itertools import combinations
from fractions import Fraction as F
from collections import Counter
from composition.campaign40 import ARCHIVE, PANELS, render, run
from composition.forty.common import get, past


def data(name):
    return get(name, ARCHIVE)


class Campaign40(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(set(PANELS), {p.stem for p in ARCHIVE.glob("*.json")})
        for panel in PANELS:
            self.assertEqual(
                (ARCHIVE / (panel + ".json")).read_text(),
                render(data(panel)) + "\n",
                panel,
            )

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
                    self.assertFalse(m & ~live())
                    if cap == 14:
                        self.assertFalse(out & ~m)
                    self.assertLessEqual((live() & ~m).bit_count(), cap)
                    total += (m & ~out).bit_count()
                    out = m
                    paid += m.bit_count()
                    high = max(high, m.bit_count())
                self.assertEqual((left, high, total), (0, 17 - cap, 17 - cap))
                for x in plan["outputs"]:
                    out &= ~(1 << abs(x))
                    if cap == 15:
                        need = max(
                            0, len(plan["outputs"]) - 1 - plan["outputs"].index(x) - cap
                        )
                        self.assertGreaterEqual(out.bit_count(), need)
                        while out.bit_count() > need:
                            out &= out - 1
                    paid += out.bit_count()
                self.assertEqual((out, paid), (0, cost))
                self.assertEqual(cost, 82 if cap == 14 else 43)

    def test_readers(self):
        from composition.thirtyseven.readers import packs

        plan = data("readers")["plan"]
        self.assertEqual(len(plan), 82)
        owners = [
            (k, set(v[:-1])) for k, (_, g) in enumerate(packs()["packs"]) for _, v in g
        ]
        seen = set()
        for i, (x, ids, tests) in enumerate(plan):
            current = {j for j, (k, g) in enumerate(owners) if x in g} - seen
            self.assertEqual(set(ids), current)
            seen.update(ids)
            self.assertLessEqual(i + 1 + len(tests), 82)
            self.assertEqual(len(ids) - 1, len(tests))
            for u, y in zip(ids, tests):
                self.assertEqual([j for j, (_, g) in enumerate(owners) if y in g], [u])
        self.assertEqual({k for j, (k, g) in enumerate(owners) if j not in seen}, {0})
        self.assertEqual(sum(len(ids) == 3 for x, ids, t in plan), 16)
        self.assertFalse(data("reader_bound")["cheaper"])

    def test_fractional(self):
        from composition.forty.certificate import verify, inequalities

        z = data("certificate")
        x = z["primal"]
        d = z["scale"]
        self.assertEqual((z["bound"], d), (377, 24))
        self.assertEqual(verify(z["dual"], d), 377)
        obj, rows = inequalities()
        self.assertTrue(all(0 <= v <= d for v in x))
        for rhs, t in rows:
            v = sum(x[i] * q for i, q in t.items())
            self.assertTrue(v == d if rhs else v >= 0)
        self.assertEqual(sum(a * b for a, b in zip(x, obj, strict=True)), 377)
        self.assertEqual(data("relax")["bound"], 16)

    def test_extended_fold(self):
        from composition.shared_fold import ORDERS, BITS, intersections

        cells = past(24, "dispatch")["cells"]
        z = data("fold")
        self.assertEqual(len(z["table"]), 232)
        A, B = z["initial"]
        self.assertEqual([v for v in range(512) if A[v] != B[v]], z["changed"])
        self.assertEqual(len(z["changed"]), 18)
        visited = [set() for _ in range(232)]
        for order, init in zip(ORDERS, [A, B], strict=True):
            Q = set(zip(init, range(512), strict=True))
            for e in order:
                for i, v in Q:
                    visited[i].add(v)
                Q = {(z["table"][i][BITS.index(e)], v | e) for i, v in Q}
            seen = set()
            while Q:
                i, v = Q.pop()
                if (i, v) in seen:
                    continue
                seen.add((i, v))
                visited[i].add(v)
                Q.update((h, v | e) for e, h in zip(BITS, z["table"][i], strict=True))
        self.assertEqual(list(map(sorted, visited)), z["outputs"])
        self.assertTrue(all(all(intersections(g, cells)) for g in visited))

    def test_private(self):
        from composition.shared_fold import BITS, ORDERS, PAIR
        from itertools import product

        cells = past(24, "dispatch")["cells"]
        for n, sample in [
            (2, [t["maximal"] for t in past(37, "fold")]),
            (3, [t["groups"] for t in get("fold")["oriented"]]),
        ]:
            for (first, _), groups in zip(ORDERS, sample, strict=True):
                count = Counter(x for g in groups for x in g)
                private = [[v for v in g if count[v] == 1] for g in groups]
                self.assertTrue(all(private))
                if n == 2:
                    self.assertGreaterEqual(
                        sum({v | 258 for v in g} == set(PAIR) for g in private), 2
                    )
                masks = [
                    0,
                    first,
                    *sorted(
                        {
                            258 | a | b | c
                            for a, b, c in product(BITS, BITS, BITS if n == 3 else [0])
                        }
                    ),
                ]
                for a, b in combinations(private, 2):
                    for i, j in product(a, b):
                        self.assertTrue(
                            any(not r[i | m] & r[j | m] for m in masks for r in cells)
                        )
        for blocks in data("exceptions"):
            self.assertEqual(sum(d for d, E in blocks), 18)
            for d, E in blocks:
                best = max(
                    sum(len(t[2]) for t in R)
                    for k in range(len(E) + 1)
                    for R in combinations(E, k)
                    if len({t[0] for t in R}) == k == len({t[1] for t in R})
                )
                self.assertEqual(sum(len(x[2]) for x in E) - best, d)

    def test_exact_overlap(self):
        from composition.killing_pilot import distance

        z = data("geometry")
        D = {
            (i, j): distance(z["sites"][i], z["sites"][j])
            for i, j in combinations(range(8), 2)
        }
        inside = z["inside"]
        for t in z["tests"]:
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
                    swap = [0, 3, 2, 1, 5, 4, 7, 6]
                    q = [0] * len(pairs)
                    for x, y in combinations([j for j in range(n) if i >> j & 1], 2):
                        v = min((x, y), tuple(sorted((swap[x], swap[y]))))
                        q[pairs.index(v)] += F(1, 2) if i.bit_count() == 3 else F(1)
                    self.assertEqual(price[i], q)
                for s, e in inside:
                    if i & s == s and e < len(price):
                        self.assertEqual(price[i], price[i | e])

                # Elementary diminishing returns imply all intersecting pairs.
                missing = [1 << k for k in range(n) if not i >> k & 1]
                for x in missing:
                    self.assertGreaterEqual(interval(slack(i | x, i))[0], 0)
                for x, y in combinations(missing, 2):
                    self.assertGreaterEqual(
                        interval(slack(i | x, i, i | y, i | x | y))[0], 0
                    )
            h = 32 if n == 7 else 128
            bound = (
                slack(7, 5, 13)
                if t["side"] < 0
                else [x + y for x, y in zip(slack(7, 69, 13, 5 | h), price[65 | h])]
            )
            self.assertEqual(price[15], bound)
            self.assertEqual(interval(bound), list(map(F, t["price"])))
            q = Counter({15: t["side"]})
            for (pos, neg), w in t["dual"]:
                self.assertGreater(F(w), 0)
                for x in pos:
                    q[x] -= F(w)
                for x in neg:
                    q[x] += F(w)
            self.assertTrue(all(v == 0 for x, v in q.items() if x.bit_count() > 3))
        z = data("diameter")
        self.assertEqual(z["collinear"], [[13, 1]])
        self.assertEqual(list(map(F, z["price"])), interval(slack(7, 5, 13)))
        self.assertEqual(run("diameter", {})["orientations"], z["orientations"])

    @staticmethod
    def rank(rows):
        piv = {}
        for a in rows:
            v = list(map(F, a))
            for i, b in sorted(piv.items()):
                if v[i]:
                    v = [t - v[i] * x for t, x in zip(v, b, strict=True)]
            if any(v):
                j = next(j for j, x in enumerate(v) if x)
                piv[j] = [x / v[j] for x in v]
        return len(piv)

    def test_wire_lifts(self):
        tests = data("ratios")
        self.assertEqual(len(tests["intersections"]), 99)
        self.assertEqual(len(tests["tests"]), 5)
        witnesses = 0
        for (a, b, c, d), count, box in data("wires"):
            self.assertNotIn("open", box["counts"])
            if not box["records"]:
                continue
            u = [a * (i & 1) + b * (i >> 1 & 1) for i in range(16)]
            v = [c * (i >> 2 & 1) + d * (i >> 3 & 1) for i in range(16)]
            for pairs, ids in box["records"]:
                witnesses += 1
                self.assertLessEqual(len(ids), 5)
                self.assertEqual(len(set(sum(pairs, []))), 2 * len(pairs))
                basis = [u, v]
                for i, j in pairs:
                    self.assertEqual(u[i] * v[j], v[i] * u[j])
                    self.assertNotEqual((u[i], v[i]), (u[j], v[j]))
                    x = u if u[i] else v
                    basis.append([x[k] if k in [i, j] else 0 for k in range(16)])

                def coefficient(z):
                    return [
                        sum(h * (-1) ** ((j & z).bit_count()) for j, h in enumerate(x))
                        for x in basis
                    ]

                q = list(map(coefficient, ids))
                self.assertEqual(
                    self.rank(q), self.rank(q + [[-sum(row) for row in basis]])
                )
        self.assertEqual(witnesses, 108)
        cube = [[(x >> i) & 1 for i in range(4)] for x in range(1, 16)]
        cases = data("circuits")["classes"]
        self.assertEqual(len(cases), 36)
        for U, blocks, _ in cases:
            self.assertEqual(sorted(sum(blocks, [])), list(range(15)))
            for i, j in combinations(range(15), 2):
                self.assertEqual(
                    any(i in group and j in group for group in blocks),
                    self.rank([*U, cube[i], cube[j]]) == 2,
                )
            v = [cube[t[0]] for t in blocks if len(t) % 2]
            self.assertEqual(self.rank(v + (U if len(U) == 1 else [])), 4)

    def test_adaptive_prices(self):
        z = data("chiral")
        self.assertEqual(z["free"], z["binary"])
        for e, f, curve in z["binary"]:
            cuts = [F(x) for x, _, _ in curve]
            for p in [*cuts, *((a + b) / 2 for a, b in zip(cuts, cuts[1:] + [F(30)]))]:
                m = min((2 * e + 1) * p, (e + 1) * p + 9 * e, 25 * e + 17)
                target = max(m + min(p, 9), min(m + p, 25 * e + 25)) if f else m
                _, u, v = next(row for row in reversed(curve) if F(row[0]) <= p)
                self.assertEqual(u + p * v, target)
        self.assertEqual(sum(len(Q) for Q in data("phase")), 15)
        for Q in data("phase"):
            for _, _, cases in Q:
                for j, k, cuts, prior, full, forget in cases:
                    self.assertEqual((prior, full), (full, forget[0]))
        self.assertEqual(data("tariffs")["tests"], 13024)
        for fee, sub, p, s, x, y in data("tariffs")["changes"]:

            def quote(t):
                _, _, cap, a, b, c, plan = t
                return fee * cap + a + F(sub) * b + F(x[1]) * c

            self.assertEqual(x[1], y[0])
            self.assertEqual(quote(x), quote(y))

    def test_dispatch(self):
        from composition.thirtyfour.fold import triple, replay

        panel = {r[1]: r for r in past(32, "fold")["literal"]}
        minima = []
        for arms, N, K, Q, M, H, log in data("dispatch"):
            self.assertEqual(log[-1], [log[-2][-1][0] - 1, None])
            minima.append(log[-2][-1][0])
            for bound, (cost, assign) in log[:-1]:
                tables = []
                for t, pairs, changes in assign:
                    x, _, n, G, H, _ = panel[t]
                    g = [q[:] for q in G]
                    h = [q[:] for q in H]
                    self.assertEqual(len(set(pairs)), 2 * int(t in arms))
                    for i in pairs:
                        self.assertEqual(len(g[i]), 2)
                        g.append(g[i][1:])
                        g[i] = g[i][:1]
                    for i, j in changes:
                        h[i][j] = n + pairs.index(h[i][j])
                    h.extend(h[q][:] for q in pairs)
                    replay(x, t, g, h)
                    tables.append([x, t, len(g), g, h, None])
                self.assertEqual(triple(tables)[0], cost)
                self.assertLessEqual(cost, bound)
        self.assertEqual(minima, [1010, 1010, 1013])

    def test_signs(self):
        for panel, T in zip(data("walsh"), data("signs"), strict=True):
            self.assertTrue(all(x == panel[0] for x in panel))
            orders, _, groups = panel[0]
            for spare, fee, S, stats in T:

                def choose(opts, n, v):
                    extra = [len(orders)] if spare in opts else []
                    return min(
                        (sum(n - c if S[k] >> j & 1 else c for j, c in enumerate(v)), k)
                        for k in opts + extra
                    )

                chosen = [choose(*g) for g in groups]
                self.assertEqual(sum(x for x, k in chosen), fee)
                self.assertEqual(Counter(k for x, k in chosen), dict(stats))

    def test_codes(self):
        for q, common, cost, plan, base, group, checks in data("codes"):
            self.assertEqual(cost, 140 + common)
            self.assertEqual(base, sum(x for x, w in group))
            rules = {x: (d, e) for x, d, e in plan[0]}
            self.assertLessEqual(len(set(rules.values())), 2)
            slots = {}
            for price, w in group:
                for d in rules[w[0]]:
                    slots.setdefault((d, w[d]), set()).add(tuple(w[:d]))
            self.assertEqual(
                base
                + sum((len(t) + 1) // 2 for t in slots.values())
                + len(set(rules.values()))
                - 1,
                cost,
            )
            for (_, w), (_, v) in combinations(group, 2):
                self.assertGreaterEqual(sum(i != j for i, j in zip(w, v)), 4)
                self.assertGreaterEqual(sum(i != j for i, j in zip(w[1:], v[1:])), 3)

    def test_selections(self):
        for m, t in data("sites").items():
            P = get("sites")[m]
            for g, strict, lo, hi, plans in t["rows"]:
                for total, ids in plans:
                    choices = [
                        rows[j] for rows, j in zip(P["states"], ids, strict=True)
                    ]
                    groups = [[v[P["sites"].index(i)] for i in g] for v in choices]
                    fees = [
                        sum(
                            any((x == b if strict else x & b) for x in v)
                            for v in groups
                        )
                        for b in (1, 2, 4, 8)
                    ]
                    self.assertEqual(fees, total)
        for series in data("founders")["result"].values():
            self.assertEqual(len(series["rows"]), 24)
            for *_, answers in series["rows"]:
                for hit, gain, overlap, joins, ids, quotes, fees in answers:
                    self.assertEqual(gain, max([0, *fees]))
                    self.assertTrue(joins <= 96 and len(ids) <= quotes <= 5)

    def test_eight_columns(self):
        from math import comb

        p = data("eighth")
        self.assertEqual(p["total"], comb(36, 8) * (1 + 28 * 4 + 168 * 8 + 210 * 16))
        seven = {
            tuple(sorted(map(tuple, s)))
            for _, _, r in get("harmonics")["supports"]
            for _, _, s, _ in r
        }
        q = data("harmonics")
        generated = {
            tuple(sorted(map(tuple, q["parents"][parent] + [[x], [y]])))
            for parent, x, y, *_ in q["accepted"]
        }
        self.assertEqual(generated, {tuple(map(tuple, t)) for t, _, _ in p["answers"]})
        self.assertEqual(len(generated), 15438)
        self.assertTrue(all(len(r) == 2 for _, r, _ in p["answers"]))
        for terms, parents, idx in p["answers"]:
            self.assertEqual(len(set().union(*terms)), 8)
            self.assertEqual(
                [
                    x[0]
                    for x in terms
                    if len(x) == 1 and tuple(tuple(y) for y in terms if x != y) in seven
                ],
                parents,
            )
            self.assertTrue(0 <= idx < len(p["graphs"]))
        for masks, cert in p["graphs"]:
            for mask, (n, clique, colors) in zip(masks, cert, strict=True):
                C = dict(colors)
                self.assertLessEqual(n, 13)
                self.assertLess(max(C.values()), n)
                self.assertTrue(
                    all(
                        C[x] != C[y]
                        for j, (x, y) in enumerate(p["edges"])
                        if mask >> j & 1
                    )
                )

    def test_directions(self):
        p = data("clocks")
        edges = data("boundary")
        old = get("clocks")
        self.assertEqual(len(p), 264)
        interior = lower = 0
        for row, control, (i, j, k, strict, lines) in zip(p, old, edges, strict=True):
            self.assertEqual(row[:3], [i, j, k])
            best, x, y = map(F, row[5:])
            self.assertTrue(0 <= x <= 1 and 0 <= y <= 1)
            interior += 0 < x < 1 and 0 < y < 1
            lower += best < F(control[6])
            boundary = min(F(q) for _, q, _ in lines)
            self.assertLessEqual(best, boundary)
            self.assertEqual(strict, best < boundary)
            self.assertEqual(F(lines[0][1]), F(control[6]))
        self.assertEqual((lower, interior, sum(r[3] for r in edges)), (184, 133, 124))

    def test_copy_prices(self):
        p = data("links")
        orig = [q[0] for g, _ in p["graphs"] for q in g if q]
        for (E, T), g in zip(p["copies"], orig, strict=True):
            self.assertEqual(len(T), 27)
            self.assertEqual(sum(bool(t[2]) for t in T), 26)
            for anchor, V, flips, paths in T:
                table = {tuple(s): (c, p) for (s, e, c), p in zip(E, V, strict=True)}
                for s, t in flips:
                    (x, u), (y, v) = table[tuple(s)], table[tuple(t)]
                    self.assertLess(x[1], y[0])
                    self.assertLess(v[1], u[0])
                for pair, lo, hi in paths:
                    self.assertEqual(lo[2], g[1][2])
                    self.assertEqual(lo[0], sum(q[0] for q in lo[3]))
                    self.assertEqual(hi[0], sum(q[1] for q in hi[3]))
                    self.assertLessEqual(lo[0], hi[0])

    def test_variation_columns(self):
        z = data("variations")
        rows = []
        for panel, coeffs in zip(
            z["dependencies"], [[-544, 217, 327], [-169, 122, 47]], strict=True
        ):
            V = {k: v for ids, Q in panel for k, v in zip(ids, Q, strict=True)}
            self.assertTrue(
                all(
                    sum(i * x for i, x in zip(coeffs, col, strict=True)) == 0
                    for col in zip(V[7456], V[7457], V[7459], strict=True)
                )
            )
            rows.append(V)
        self.assertEqual(self.rank([v + rows[1][i] for i, v in rows[0].items()]), 4)
        self.assertEqual(z["learned"], 3)

    def test_versions(self):
        count = 0
        for _, rows in data("eml"):
            for _, _, (old, new) in rows:
                ((a, b),) = [p for h, g, p in new[-1] if p]
                self.assertLessEqual(max(a[1], b[1]), min(a[2], b[2]))
                for i in [0, 3, -1]:
                    self.assertNotEqual(a[i], b[i])
                self.assertEqual(
                    [x - y for x, y in zip(new[:5], old[:5])], [2, 0, 2, 0, 0]
                )
                count += 1
        self.assertEqual(count, 192)

    def test_offsets_and_joins(self):
        (p,) = data("cohorts")
        length, _, words = p["prefix"]
        self.assertEqual(sum(2**b for b in p["offsets"]), p["mass"])
        self.assertEqual((p["mass"] - 1).bit_length(), length)
        taken = 0
        for i, k, code in words:
            self.assertEqual(k + p["offsets"][i], length)
            self.assertEqual(code << (length - k), taken)
            taken += 1 << (length - k)
        self.assertEqual(taken, p["mass"])
        r = data("rival")
        self.assertEqual(len(r["periods"]), 30)
        self.assertLess(max(x[-1] for x in r["periods"]), 6 * 3**9)

        def advance(x, s):
            v = 3 * x + s
            return v // (v & -v)

        for panel, price in [(r, 7), (r["zero_depth"], 4)]:
            (win,) = panel["winners"]
            self.assertEqual(win[0], price)
            for sign, row in zip([-1, 1], win[-1], strict=True):
                _, left, right, (x, y, h), t, u = row[-1]
                self.assertEqual(advance(advance(x, sign), sign), h)
                self.assertEqual(advance(y, sign), h)
                self.assertNotEqual(t, u)
                self.assertEqual((x // 6) % 3 ** win[3], left[1])
                self.assertEqual((y // 6) % 3 ** win[4], right[1])
        self.assertEqual(render(run("rival", {})), render(r))

    def test_held_keys(self):
        t = data("meta")
        self.assertEqual(len({tuple(sorted(x[3])) for x in t["samples"]}), 291)
        self.assertEqual(len(t["skipped"]), 17)
        self.assertTrue(all(y[1] == t["held"][0][1] for y in t["held"]))
        self.assertEqual(
            [
                sum(
                    z.get(q, 0)
                    for q in ("index_reads", "discovery", "validation_coordinates")
                )
                for z, _, _ in t["held"][1:]
            ],
            [52417, 46715, 97682, 79099],
        )
        self.assertEqual(len(data("policies")["execution"]["shared"]), 200)

    def test_reduced_boxes(self):
        z = get("jones")["results"]
        for x, y in zip(data("jones")["results"], z, strict=True):
            x.pop("memo")
            self.assertEqual(x, y)
        t = data("higher")["results"]
        self.assertTrue(all(not r["unresolved"] and not r["counts"] for r in t))
        self.assertEqual(sum(r["memo"][2] for r in t), 931008046)

    def test_translates(self):
        from math import isqrt

        z = data("diameter")["translated"]
        self.assertEqual(len(z), 50)
        for c, exact, rows in z:
            D = 2 * c + 1
            self.assertEqual(exact, isqrt(D) ** 2 != D)
            for a, b, delta in rows:
                self.assertGreater(a, b)
                n = a + b
                # Squaring the coordinate sum once gives a rational radicand test.
                target = F(2 * D * (n + 2), c + 1) - 2 * (n + 1)
                self.assertEqual(target**2 == 4 * (2 * a + 1) * (2 * b + 1), exact)
            self.assertLess(F(rows[-1][-1]), F(5, 10**8))

    def test_purchases(self):
        from math import comb

        p = data("fox")
        self.assertEqual(p["ties"], 6909)
        self.assertEqual(F(p["ratio"]), F(1, 40))
        z = p["certification"]
        r = data("rays")
        self.assertEqual(len(r["rays"]), 4)
        counts = Counter()
        for row, (trio, width, ids) in zip(z["checks"], r["records"], strict=True):
            self.assertEqual(row[:2], [trio, width])
            self.assertEqual(row[3], comb(width, 4) * row[2])
            counts[tuple(trio)] += row[2]
            _, proof, extra = row[-1]
            self.assertEqual((len(proof), proof.count(-2)), (row[4], len(extra)))
            self.assertEqual(len(ids), len(extra))
            self.assertTrue(all(0 <= j < len(r["rays"]) for j in ids))
        self.assertEqual(
            counts, Counter({t: 104 for t in combinations(z["purchase"], 3)})
        )
        self.assertEqual(sum(row[3] for row in z["checks"]), 12434950)
        for u, checks in r["rays"]:
            self.assertEqual(len(checks), 3)
            self.assertTrue(all(x or y for a, b, x, y in checks))

    def test_paid_split_frontier(self):
        for addr, parents, rows, pending, hist, stored in data("rdic"):
            self.assertEqual(pending, 0)
            self.assertNotIn("wide", hist)
            options = {}
            seen = set()
            widths = set()
            for history, width, loss, bill, (_, trace), observed in rows:
                prefix = ()
                for key, count, index in history:
                    self.assertEqual(options.setdefault(prefix, count), count)
                    self.assertTrue(0 <= index < count)
                    prefix += (index,)
                self.assertNotIn(prefix, seen)
                seen.add(prefix)
                extra = sum(t[3] - t[2] for t in trace)
                self.assertIn(extra, [0, 1])
                widths.add(width - extra)
                self.assertGreaterEqual(loss, 1)
                self.assertLessEqual(loss, bill)
            self.assertEqual(widths, {117 if addr >= 0 else 44931})
            self.assertFalse(seen.intersection(options))
            self.assertEqual(
                {k + (i,) for k, n in options.items() for i in range(n)},
                (seen | set(options)) - {()},
            )

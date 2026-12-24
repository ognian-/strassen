"""Independent arithmetic, physical replay and certificate checks for LII."""

import json
import unittest
from collections import Counter
from fractions import Fraction as Q
from functools import reduce
from itertools import combinations, product
from math import comb
from operator import or_, xor

from composition.campaign52 import ARCHIVE, PANELS, run
from composition.fiftytwo.common import old, past
from test_composition49 import target, tensor
from test_composition50 import prices


def saved(k):
    return json.loads((ARCHIVE / (k + ".json")).read_text())


def basis_span(xs):
    a = {0}
    for x in xs:
        a |= {y ^ x for y in a}
    return a


def outer(y, z):
    return sum(z << (9 * i) for i in range(9) if y >> i & 1)


class Campaign52(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(len(PANELS), 52)
        self.assertEqual(set(PANELS), {p.stem for p in ARCHIVE.glob("*.json")})
        for panel in PANELS:
            self.assertTrue(saved(panel), panel)
        with self.assertRaises(ValueError):
            run("unlisted", {})

    def test_compulsory(self):
        from composition.fiftytwo.seams import PA, PB, A, B, pair, segments

        sh = (8, 3, 4)
        S = tuple(sorted(t for _, q in segments(2) for t in q))
        self.assertEqual(tensor(sh, S), target(sh))

        def measure(T):
            return prices(sh, tuple(sorted(T)), 1, 2, (4, 4), (8, 8))

        # Unsplit descent over the entire 80-term state.
        self.assertEqual(measure(S), [59, 57, 55])
        data = saved("seams")
        for (G, sign), record, expected, j in zip(
            ((A, PA), (B, PB)),
            data["pairs"],
            ([8, 7, 7], [9, 11, 9]),
            (13, 25),
            strict=True,
        ):
            left, right = pair(2, 0, G, sign)
            self.assertEqual(measure(left + right), expected)
            apart = [a + b for a, b in zip(measure(left), measure(right))]
            self.assertEqual(apart[-1], expected[-1] + 1)
            u, v = pair(2, 0, G, sign, 1 << G.index(j))
            self.assertEqual(measure(u)[-1] + measure(v)[-1], expected[-1])
            self.assertEqual(sorted(u + v), sorted(left + right))
            self.assertEqual(
                record["path"]["paths"],
                [[3, k, 1] for k in (1, 2)]
                if j == 13
                else [[5, k, 1] for k in range(5)],
            )
            self.assertEqual(
                sum(q[1] for q in record["flips"][0]), 18 if j == 13 else 300
            )
        self.assertEqual([x[1] for x in data["control"]], [1] * 4)
        self.assertEqual(data["control_prices"][0], data["control_prices"][1])

    def test_live_masks(self):
        d = saved("path")
        self.assertEqual(len(d["templates"]), 24)

        def price(seq, begin, end):
            wired = begin
            for i, t in enumerate(seq):
                rest = reduce(or_, seq[i:], end)
                yield (wired & rest).bit_count()
                wired |= t
            yield (wired & end).bit_count()

        for parts, start, end, bound, seq in d["templates"]:
            self.assertEqual(sorted(seq), parts)
            self.assertLessEqual(max(price(seq, start, end)), bound)
            self.assertLessEqual(bound, 6)
        for n, R in d["trials"]:
            a, b = (n - 1) // 2, n // 2
            self.assertEqual(
                [q[0] for q in R], [29 * n + b, 28 * n + 3 * a + b, 27 * n + 3 * a + b]
            )
            for size, _, peaks, seq in R:
                self.assertEqual(len(seq), size)
                self.assertLessEqual(max(price(seq, 0, 0)), 6)
                for w, z in enumerate(peaks, 1):
                    self.assertLessEqual(z, 6 + w)

    def test_common_quotient(self):
        d = saved("split")
        _, _, v, _, (_, _, T) = next(r for r in past(44, "lift") if r[:2] == [19, 0])
        M = reduce(xor, (outer(y, z) for x, y, z in T if x & v))
        n, _, (rank, Y, Z, projected) = d["proofs"][-1]
        sy, sz = basis_span(Y), basis_span(Z)

        def quotient(q):
            return reduce(
                xor,
                (
                    outer(
                        min(y ^ (1 << i) for y in sy),
                        min(z ^ ((q >> (9 * i)) & 511) for z in sz),
                    )
                    for i in range(9)
                ),
            )

        self.assertEqual(quotient(M), projected)

        def size(q):
            return len(basis_span([(q >> (9 * i)) & 511 for i in range(9)]))

        self.assertEqual(size(projected), 1 << rank)
        pairs = set()
        self.assertEqual([len(d["types"]), len(d["classes"]), rank], [132, 7, 3])
        seen = set()
        for tag, k, L, lift in d["types"]:
            self.assertIsNone(lift)
            self.assertEqual(k, 3)
            for x, y, z in L:
                pairs.add((y, z))
                self.assertTrue(y in sy or z in sz)
            # Replay a representative upper witness, then recheck membership
            # of its residual on all lists with the same tag.
            residual, mask = d["proofs"][tag][-1]
            if tag not in seen:
                self.assertEqual(
                    M
                    ^ reduce(
                        xor,
                        (outer(y, z) for i, (_, y, z) in enumerate(L) if mask >> i & 1),
                        0,
                    ),
                    residual,
                )
                seen.add(tag)
            self.assertIn(residual ^ M, basis_span([outer(y, z) for _, y, z in L]))
            self.assertEqual(size(residual), 8)
            self.assertEqual(sum(count for k, count in d["classes"][tag]), 8192)
        self.assertEqual(len(pairs), n)
        self.assertEqual(n, 34)

    def test_strict_boundaries(self):
        D = saved("clocks")
        self.assertEqual((len(D["cells"]), sum(D["cells"])), (134, 9088))
        E = list(map(int, D["E"]))
        a, b, c, d, e, f = map(int, D["W"])
        A, B = map(Q, D["radius"])
        self.assertLess(A, B)
        self.assertLess(B - A, Q(1, 10**35))
        for i, p in enumerate(map(Q, D["critical"])):
            u = (10**11 * p - 48242620697) / 3
            self.assertTrue(0 < u < 1)
            self.assertEqual(E[0] + u * (E[1] + u * E[2]) < 0, not i)
            for k, h in enumerate((A, B)):
                self.assertEqual(
                    a + b * u + h * (c + d * u + h * (e + f * u)) < 0, not k
                )
            self.assertGreater(c + d * u + 2 * A * (e + f * u), 0)
        t = saved("chiral")
        self.assertEqual([x[0] for x in t["first"]], ["16", "16", "49/3", "55/3"])
        self.assertEqual(t["common"][0], "50/3")
        for (root, d, proof), trial in zip(
            t["intervals"], [*t["first"], t["common"]], strict=True
        ):
            self.assertEqual(max(map(Q, root)), Q(trial[0]))
            for (cap, (base, slope)), v in zip(proof, trial[2], strict=True):
                self.assertGreater(Q(cap), Q(1, 100))
                self.assertGreaterEqual(Q(base) + Q(cap) * Q(slope), 0)
                self.assertEqual(Q(v[-1][0]) - Q(v[-1][1]), Q(base) + Q(slope) / 100)
                self.assertGreater(Q(v[-1][0]), Q(v[-1][1]))
        self.assertTrue(all(x[1] == [True, False] for x in t["order"]))

    def test_margin_curve(self):
        v = saved("regions")
        S, policies = old("phase")
        self.assertEqual(len(v["pairs"]), comb(18, 2))
        a, b, K, h, L = map(int, v["parameters"])
        self.assertEqual((a + b, a + 768 * S, b - a - 512 * S), (K, L, 474204))
        m1, m2, m3 = map(int, v["changes"])
        self.assertTrue(0 < m1 < m2 < m3)
        self.assertEqual((m1 + K, m2 + L, m3 + b), (4096 * S, 4096 * S, 4352 * S))
        for pair, A, B in policies:
            for m in (Q(1, 3), m1, m1 + 1, m2, m2 + 1, m3):
                if pair in v["first"] and m <= m1:
                    x, y = (
                        (a + m, b + m)
                        if pair[0] == [1, 5]
                        else (b - 512 * S + m, a + 512 * S + m)
                    )
                elif pair == v["second"] and m >= m1:
                    x, y = max(4096 * S, L + m), m
                else:
                    continue

                def value(rows, x=x, y=y):
                    return min(
                        max(
                            w + i // 4 * x + i % 4 * y
                            for i, w in enumerate(row)
                            if w >= 0
                        )
                        for row in rows
                    )

                self.assertLessEqual(value(B), h)
                self.assertGreaterEqual(value(A), h + m)
                self.assertEqual(
                    abs(x) + abs(y), min(K + 2 * m, max(4096 * S + m, L + 2 * m))
                )

    def test_geometry(self):
        z = saved("geometry")
        w = z["wheel"]
        self.assertEqual(sum(Q(n, 2**d) for d, n in w["hist"]), 1)
        self.assertLess(5 * w["bound"], 7 * w["scale"])
        self.assertEqual([x for x, y in w["target"]], list(range(50950, 51050, 5)))
        self.assertGreater(min(y for x, y in w["target"]), 140000)
        for (_, _, records), max_width in zip(
            z["triangles"], [7, 3, 7, 3, 8, 3], strict=True
        ):
            self.assertEqual(records[-1][0], max_width + 1)
            self.assertLess(records[-1][-1][-1][1], 0)
            for _, _, t, *_ in records[:-1]:
                self.assertIsNotNone(t)
                self.assertTrue(all(Q(v) > 0 for _, _, v in t))

    def test_moments(self):
        z = saved("planes")
        self.assertEqual([q["partitions"] for q in z[0]], [301, 90])
        self.assertEqual([q["exceptional"] for q in z[1]], [8, 30, 6, 2])
        D = saved("secants")
        self.assertEqual([v[3] for v in D], [0, 0, 0, 510, 66, 400, 152])
        self.assertEqual(D[0][2]["determinant"], 27)
        self.assertEqual([r[1] for r in D], [True] * 3 + [False] * 4)
        self.assertEqual([r[0] for r in D[:3]], [3, 4, 5])

    def test_banks_and_reopened_cases(self):
        d = saved("banks")
        masks = d["obligations"]
        self.assertFalse(reduce(lambda a, b: a & b, masks))
        matches = [
            (i, j)
            for i, j in combinations(range(max(masks).bit_length()), 2)
            if all(((1 << i) | (1 << j)) & x for x in masks)
        ]
        self.assertEqual(len(matches), d["ties"])
        self.assertIn(tuple(d["dual"][0]), matches)
        self.assertEqual(d["count"], 266)
        f = saved("fox")
        self.assertEqual(f["purchases"], 8347680)
        self.assertEqual(len({t["price"] for t in f["answers"]}), 1)
        self.assertEqual([t["missing"] for t in f["answers"]], [15, 23, 26])
        for t in f["answers"]:
            self.assertNotIn(t["missing"], t["best"])
            self.assertEqual(len(t["best"]), 7)
            self.assertEqual(t["critical"][0][:2], [0, 0])

    def test_mark_transport(self):
        from math import factorial

        z = saved("marked")
        self.assertTrue(all(not r[4] for r in z["finite"][:-1]))
        self.assertEqual(z["finite"][-1][:5], [8, 2, 24, 18, 54])

        def mul(x, y):
            return [x[i] for i in y]

        I = list(range(8))
        U = [1, 2, 0, 4, 5, 3, 6, 7]
        for size, a, v, r, orders in z["finite"][-1][-1]:
            self.assertEqual(size, 18)
            self.assertEqual(orders, [[20160, 192], [40320, 192]])
            self.assertEqual(mul(a, a), I)
            self.assertEqual(mul(U, mul(v, U)), mul(v, mul(U, v)))
            h = mul(U, v)
            self.assertEqual(mul(h, mul(h, h)), r)
            self.assertEqual(mul(r, r), I)
        # With opposed stems the two marked points must both be fixed for
        # cancellation. With equal stems their unordered set may be fixed.
        for n, rows in z["classes"]:
            count = {tuple(k): v for k, v in rows}
            for sign in (-1, 1):
                m = (1 if sign == -1 else 2) * factorial(n - 2) - 1
                self.assertEqual(count.get((sign, 8), 0), m)
                self.assertEqual(count.get((sign, 7), 0), factorial(n) - 1 - m)
        for _, _, degree, _, (word, left, right) in z["examples"]:
            self.assertEqual(len(word), degree)
            self.assertNotEqual(left, right)

    def test_histories(self):
        v = saved("histories")
        self.assertEqual([(k, r) for k, r in v["prefixes"] if r], [(2, ["10101"])])
        self.assertEqual(v["tests"]["true"], 18687)
        self.assertEqual(v["tests"]["local"], 6537)
        self.assertEqual(v["tests"]["outside"], 5607)

        def advance(x, n):
            total = 0
            for _ in range(n):
                b = x % 2
                x = (x * 3 + 1) // 2 if b else x // 2
                total += b
            return x, total

        x, y, q, *_ = v["outside"]
        self.assertGreater(Q(q), 54)
        self.assertEqual(advance(x, 8), (7648, 3))
        self.assertEqual(advance(y, 8), (283, 0))
        self.assertEqual(advance(x, 19), advance(y, 19))
        for u, w, _, z, _ in v["witness"][2:]:
            a, n = advance(u, 4)
            self.assertEqual((a, n), (3 * w + 1, 2))
            candidates = [i for i in range(1, u) if advance(i, 4) == (w, 1)]
            self.assertEqual(min(candidates, default=None), z)
        n, size, counts = v["profiles"][-1]
        self.assertEqual(size, 1 << n)
        # Independently build occupied residue sets by the last bit.
        levels = [{0}]
        for i in range(n):
            new = [set() for _ in range(i + 2)]
            for j, row in enumerate(levels):
                new[j].update(row)
                new[j + 1].update((3 * x + (1 << i)) % 3 ** (j + 1) for x in row)
            levels = new
        self.assertEqual(counts, list(map(len, levels)))
        self.assertEqual(sum(counts), 68835)

    def test_joint_dates(self):
        from composition.fiftytwo.allocation import data

        d = saved("allocation")
        self.assertEqual(d["control"][2], [[3, 2]])
        self.assertTrue(all(r[:2] in [[4, 7], [7, 4]] for r in d["control"][3]))
        for t, s, dates, upper, (margins, arcs, (spent, hist)) in d["rows"]:
            dates0, levels = data(t, s)
            self.assertEqual(dates0, dates)
            self.assertTrue(all(z >= 0 for _, _, z in margins))
            self.assertEqual(spent, 8 * upper[-1][0])
            total = Counter()
            use = Counter()
            for a, b, r, j, k in arcs:
                self.assertIn((b - a) % 81, [3**r, 81 - 3**r])
                self.assertGreater(k, 0)
                total[j, r] += k
                use[a, 1, j] += k
                use[b, 2, j] += k
            self.assertEqual(total, Counter({tuple(k): v for k, v in hist}))
            for j, L in enumerate(levels, 1):
                cap = (
                    min(
                        sum(bool(z & 1) for z in L),
                        sum(bool(z & 2) for z in L),
                        sum(bool(z) for z in L) // 2,
                    )
                    // 4
                )
                self.assertEqual(cap, upper[j - 1][0])
                for r in range(4):
                    self.assertEqual(sum(total[u, r] for u in range(1, j + 1)), cap)
            # Verify Hall directly for all 63 subsets of the six demands,
            # including non-prefix subsets, without trusting a rounded flow.
            supply = [Counter() for _ in range(81)]
            for idx, words in enumerate(zip(*levels)):
                m = sum(
                    bool(w & b) << (j + (b - 1) * 3)
                    for b in (1, 2)
                    for j, w in enumerate(words)
                )
                supply[idx % 81][m] += 1
            for h, pool in enumerate(supply):
                req = [use[h, b, j] for b in (1, 2) for j in (1, 2, 3)]
                for m in range(1, 64):
                    self.assertLessEqual(
                        sum(w for i, w in enumerate(req) if m >> i & 1),
                        sum(c for k, c in pool.items() if k & m),
                    )
        trits = saved("rival")["trits"]
        self.assertEqual(
            [(k, n) for k, n, _, _ in trits if n], [([0, 1, 1], 10), ([2, 1, 1], 2)]
        )
        self.assertTrue(all(max(r[-1]) == 0 for r in trits))

    def test_calendar_certificate(self):
        from composition.fiftytwo.calendar import model, plan, unit_bound

        cal = saved("calendar")
        self.assertEqual(cal["control"], 12**4)
        self.assertEqual([x[0] for x in cal["weighted"]], [4, 1, 6])
        records = [
            (j, k, i, row)
            for j, k, _, rows in cal["compiler"]
            for i, row in enumerate(rows)
            if row[0] != row[1]
        ]
        self.assertEqual(len(records), 1)
        j, k, i, row = records[0]
        self.assertEqual((j, k, i), (1874, "12", 8))
        solo, combo, swap, left, right, both, price, cert = row
        self.assertIsNone(swap)
        self.assertEqual((solo, combo), (50, 51))
        charges = dict(price)
        p = plan(past(45, "third")["cases"][j][1:])
        masks, alive, _, uses = model(p, 0)
        dates = dict(past(50, "spells")["controls"])[j][k][3]
        slots = []
        for op in [*dates, 0]:
            available = {
                x for x, t in uses.items() if x & alive == 0 and t & (alive | 1)
            }
            slots.append(
                (
                    max(0, len(available) - int(k)),
                    {x for x in available if not x & masks.get(op, 0)},
                )
            )
            if op:
                alive ^= 1 << op
        self.assertFalse(alive)
        for coupled, rows in enumerate([left + right, both]):
            value = 0
            for index, seq in enumerate(rows):
                prev = 0
                for x, (d, S) in zip(seq, slots, strict=True):
                    self.assertFalse(x & ~sum(S))
                    self.assertEqual(x.bit_count(), max(0, d - index))
                    value += sum(charges[t] for t in S if t & x & ~prev)
                    prev = x
            if coupled:
                self.assertTrue(all(not y & ~x for x, y in zip(*rows)))
            bound, N, w = cert[coupled]
            self.assertEqual(unit_bound(slots, charges, coupled, w), cert[coupled])
            self.assertEqual((value, N), (bound, 1000 * value))

    def test_deadlines(self):
        from pysat.card import CardEnc
        from pysat.solvers import Solver

        from composition.fortyeight.displacement import run as source

        for radius, (z, bound) in enumerate(
            zip(saved("boxes"), (2, 3, 5, 7, 0), strict=True)
        ):
            self.assertEqual(z["forced"], [[2, 1]] if radius < 4 else [])
            self.assertEqual(len(z["first"] or []), bound)

            def audit(clauses, expired, payments, extras, ids, z=z, bound=bound):
                by_key = {tuple(ids.obj(p)[1:]): p for p in payments}
                rest = [by_key[tuple(x)] for x in z["labels"]]
                with Solver(name="cadical195", bootstrap_with=clauses) as s:
                    for m in z["forced"]:
                        self.assertFalse(s.solve(assumptions=[-by_key[tuple(m)]]))
                    for paid in z["dual"]:
                        self.assertTrue(
                            s.solve(
                                assumptions=[
                                    -u for i, u in enumerate(rest, 1) if i not in paid
                                ]
                            )
                        )
                    if not bound:
                        self.assertTrue(
                            s.solve(
                                assumptions=[-v for v in rest]
                                + [ids.id(("p", *pair)) for pair in z["calendar"]]
                            )
                        )
                        return
                    core = [by_key[tuple(x)] for x in z["first"]]
                    self.assertFalse(s.solve(assumptions=[-v for v in core]))
                    for w, positions in z["calendar"]:
                        mask = [-v for v in core if v != by_key[tuple(w)]]
                        self.assertTrue(
                            s.solve(
                                assumptions=mask
                                + [ids.id(("p", *pair)) for pair in positions]
                            )
                        )
                    sizes = CardEnc.atmost(
                        list(range(1, len(rest) + 1)), bound=bound - 1
                    )
                    with Solver(
                        name="cadical195", bootstrap_with=z["dual"] + sizes.clauses
                    ) as h:
                        self.assertFalse(h.solve())

            source({}, None, radius=radius, zero=True, audit=audit)

    def test_transfer(self):
        z = saved("transfer")
        for k, r, n, m in z["halls"]:
            self.assertEqual((n, m), (comb(k, r), k - r + 1))
        for k, t, fixed, n, paths in z["fees"]:
            self.assertEqual(n, k - 1 + t - int(fixed and k > 1))
            self.assertEqual(len(paths), n)
            self.assertTrue(all(len(set(p)) == k for p in paths))
        for c, (M, smith, _, rows) in enumerate(z["block"], 1):
            from math import prod

            det = sum(
                M[0][i] * (M[1][i - 2] * M[2][i - 1] - M[1][i - 1] * M[2][i - 2])
                for i in range(3)
            )
            self.assertEqual(abs(det), prod(smith))
            self.assertEqual(smith, [1, 3, 9 * c])
            self.assertEqual(
                [len(x[3][0]) if x[2] else 0 for x in rows[:3]],
                [3, 4, 9] if c == 1 else [3, 7, 0],
            )

    def test_local_and_global(self):
        q = saved("fold")
        self.assertEqual(q["counts"]["compatible"], 91)
        for item in q["feasible"]:
            self.assertEqual(item["answers"], [None, None])
            self.assertEqual(item["empty"], [])
            (a, A), (b, B) = item["core"]
            self.assertEqual((a, A), (0, [0]))
            self.assertIn(b, [141, 165, 172])
            self.assertEqual(
                set(product(A, B)), {(x, y) for x, y, _ in item["certificate"]}
            )
        for i, row in enumerate(saved("eml")):
            self.assertEqual(row[4][0], 4 - i)
            self.assertEqual(row[5][:2], [2, 13])
            self.assertEqual(row[-1][1], [17, 111])
            if not i:
                self.assertTrue(all(not (a and b) for (_, _, a, b), _ in row[2]))
        a, b, c, w, (installs, proofs) = saved("witness")
        self.assertEqual([len(t["missing"]) for t in (a, b, c)], [14, 11, 4])
        self.assertEqual(installs, [762])
        self.assertEqual(installs[0].bit_count(), 7)
        self.assertEqual(sum(n for k, n in proofs[0][-1]), 5 * comb(18, 2))
        self.assertEqual(max(t[3] for t in w), 3)

    def test_search_schedules(self):
        z = saved("rotations")
        self.assertEqual(len(z), 144)
        flat = [t for row in z for t in row]
        self.assertEqual(max(t[2] for t in flat), 13)
        self.assertEqual(Counter(t[4] for t in flat)[3], 16)
        self.assertEqual(max(t[4] for t in flat), 3)
        for q in saved("dispatch"):
            self.assertEqual(q[4], {None: 244, 64: 244, 4: None, 16: 0}[q[1]])
        stock, traces, _ = saved("stock")
        self.assertEqual(stock["pruned"], stock["second"])
        self.assertEqual(stock["column"] + stock["value"], 744155)
        self.assertEqual((stock["pending2"], traces), (82, []))
        relaxed, physical = saved("marks")
        self.assertEqual((relaxed["total"], physical["total"]), (2**22, 96))
        self.assertEqual([len(r["common"]) for r in (relaxed, physical)], [3, 6])
        s = saved("smooth")
        self.assertEqual(
            [sum(row[3][i][1] for row in s) for i in [0, 2, 4, 6, 9]], [4, 4, 6, 6, 6]
        )
        self.assertEqual(
            [sum(row[3][i][0] for row in s) for i in [4, 6, 9]], [64948, 78469, 49717]
        )
        self.assertEqual(
            Counter(row[3][0][3][2] for row in s if row[3][0][3]),
            {"infeasible": 7, "tie": 2},
        )

    def test_physical_labels(self):
        for row in saved("priority"):
            bits = len(row["orders"])
            self.assertEqual(len(row["records"]), 2**bits - 1)
            self.assertEqual(
                sum(t[2] for t in row["records"]), 118091 if bits == 8 else 2994
            )
            lookup = {t[0]: t[3] for t in row["records"]}
            for i in range(bits):
                self.assertTrue(any(v != lookup[k | 1 << i] for k, v in lookup.items()))
        for row, count in zip(saved("receipts"), [71, 49] * 2, strict=True):
            self.assertFalse(any(row["native"]))
            self.assertEqual(row["counts"], {"all": count, "none": 213 - count})
            self.assertEqual(len(row["strict"]), count)

    def test_stock_normalization(self):
        z = saved("stock")[2]
        self.assertEqual(z["control"], [21440, 15])
        self.assertEqual(
            sorted(n for x, y, n in z["unmatched"]), [45, 45, 162, 162, 180]
        )
        for raw, canonical, _ in z["unmatched"]:
            self.assertNotEqual(raw, canonical)
            self.assertEqual(
                canonical,
                min(
                    [
                        [
                            [i * t for i in v]
                            for v, t in zip(raw, (a, b, a * b), strict=True)
                        ]
                        for a, b in product([1, -1], repeat=2)
                    ]
                ),
            )
        self.assertEqual(
            z["entries"], [[0, 324, 0], [1, 90, 45], [2, 90, 0], [5, 90, 90]]
        )
        self.assertEqual(z["delays"], [[i, 2 * i - 2] for i in range(2, 11)])
        self.assertEqual(
            z["tests"],
            dict(
                column=723125,
                value=6752,
                replaceable=274262,
                states=21351,
                **{"pass": 5998},
            ),
        )
        self.assertEqual(sum(n for _, n in z["deficit"]), 21351)
        starts = Counter()
        successes = Counter()
        for (n, changed, third, overflow), count, covered in z["terms"]:
            self.assertNotEqual(changed, 1)
            self.assertLessEqual(third, changed)
            self.assertLessEqual(covered, 90)
            starts[n] = max(covered, starts[n])
            if not overflow:
                successes[n] += count
        self.assertEqual(starts, {1: 90, 2: 90, 3: 90})
        self.assertEqual(successes, {1: 90, 2: 3788, 3: 192164})
        d = z["verified"]
        self.assertEqual((d["local"], d["bags"]), (748, 1784))
        self.assertEqual(
            d["histogram"],
            [
                [[1, 31], 72],
                [[1, 32], 18],
                [[2, 31], 3068],
                [[2, 32], 720],
                [[3, 31], 162952],
                [[3, 32], 29196],
            ],
        )
        self.assertEqual(sum(t for _, t in d["origins"]), 196026)

    def test_stock_orders(self):
        # Expand the archived signed terms directly. No use of the join or
        # reversal predicates, the Plan 29 witness dictionary or its simulator.
        d = saved("stock")[2]["verified"]

        def signed_sum(side):
            c = Counter()
            for v in side:
                for a, b, e in product(*d["values"][v]):
                    c[abs(a), abs(b), abs(e)] += 1 if a * b * e > 0 else -1
            return c

        columns = [
            tuple(tuple(sorted(map(abs, v))) for v in term) for term in d["values"]
        ]
        counts = Counter()
        seen = set()
        for n, bound, word in d["orders"]:
            key = json.dumps(word)
            self.assertNotIn(key, seen)
            seen.add(key)
            counts[n, bound] += 1
            self.assertEqual(len(word), 16 + 2 * n)
            live = set(d["initial"])
            peak = len(live)
            for take, give in word:
                self.assertEqual(signed_sum(take), signed_sum(give))
                self.assertTrue(live.issuperset(take))
                live.difference_update(take)
                self.assertTrue(live.isdisjoint(give))
                live.update(give)
                self.assertEqual(len(live), len({columns[v] for v in live}))
                peak = max(peak, len(live))
            self.assertEqual(sorted(live), d["terminal"])
            self.assertEqual(peak, bound)
        self.assertEqual((counts[1, 31], counts[1, 32]), (72, 18))
        self.assertEqual(len(counts), 6)

    def test_stock_history(self):
        data = saved("stock_history")
        self.assertEqual(
            [row[-1] for row in data["changes"]], [13530, 330, 0, 0, 90, 254, 254, 254]
        )
        self.assertEqual(data["covered"], [[44, 84], [45, 90]])
        self.assertEqual(len({json.dumps(x) for x in data["splits"]}), 41)
        self.assertIn(data["donor"], data["join"][0])

        def signed_sum(side):
            c = Counter()
            for term in side:
                for a, b, h in product(*term):
                    c[abs(a), abs(b), abs(h)] += 1 if a * b * h > 0 else -1
            return c

        self.assertEqual(*map(signed_sum, data["join"]))
        for pair in data["splits"]:
            self.assertEqual(signed_sum(pair), signed_sum([data["donor"]]))
        heights = Counter()
        delays = Counter()
        for (lag, out, inside), n in data["intervals"]:
            delays[lag] += n
            heights[44, max(out, inside + 2)] += 41 * n
            heights[45, max(out, inside)] += n
        self.assertEqual(delays, {d: 2 * (d - 1) * (11 - d) for d in range(2, 11)})
        self.assertEqual(heights, {tuple(k): v for k, v in data["peaks"]})
        self.assertEqual(data["limit"], 32)
        self.assertEqual(
            data["verified"]["histogram"], [[[1, 31], 5324], [[1, 32], 7634]]
        )

    def test_decision_menus(self):
        D = saved("menus")
        self.assertEqual(len(D["arms"]), 24)
        for req, positions, mode, lines in D["arms"]:
            for f in [Q(0), Q(1, 2), Q(1), Q(3, 2), Q(2), Q(5)]:
                pieces = [q for lo, q in lines if Q(lo) <= f][-1]
                observed = [r[0] + r[1] * f if r else None for r in pieces]
                if mode == "both" or (len(positions) == 3 and mode == "arms"):
                    expected = [None, 5 + f]
                elif req == 2 and positions == [0, 2]:
                    expected = [6, 3 + f]
                elif req == 3 and positions == [1, 2]:
                    expected = [6, min(3 + 2 * f, 4 + f)]
                else:
                    expected = [6 + f, min(3 + 2 * f, 5 + f)]
                self.assertEqual(observed, expected)
        self.assertEqual(sum(r[1] for r in D["palette"]["census"]), 3**9)
        self.assertEqual(
            D["palette"]["minimal"],
            [
                [[2, 0], 3],
                [[3, 0], 27],
                [[4, 0], 30],
                [[5, 4], 3],
                [[6, 4], 38],
                [[9, 5], 1],
            ],
        )
        self.assertEqual(
            [x[-1] for x in D["noise"] if x[1] == "either"], ["1/2", "1/2", "0"]
        )
        self.assertEqual(D["capacity"][0], {"(0, 1)": 792, "disconnected": 76})
        self.assertEqual(sum(x[1] for x in D["long"][0]), 480)
        for ban, seq in D["long"][1]:
            self.assertNotIn(ban, seq)
            self.assertIn(-1, seq)
            self.assertEqual(len(set(seq)), 13)
            self.assertFalse({4, 7} <= set(seq))
        t = saved("transport")
        self.assertIsNone(t[0][2])
        self.assertEqual(t[1][3][1][1], 27)
        self.assertEqual(t[2][3][0][-1][1], [2, 4, 5])
        self.assertIn([[], 1, 1, 1], [x[:4] for x in t[1][2]])
        self.assertEqual([t[3] for t in saved("walsh")["intervals"]], [0, 0, 0, 1])
        self.assertEqual(saved("walsh")["intervals"][-1][5], 165888)
        h = saved("harmonics")
        self.assertEqual(len(h["uniform"]), 105)
        self.assertEqual([t[0] for t in h["trials"]], [[7, 40]])
        for i, n, P, _ in h["trials"][0][1]:
            self.assertEqual((n, P), (6, [33, 34, 36]))
            roots = [
                {next(x for x in v if x != i) for v, _ in q if i in v}
                for q in h["choices"]
            ]
            self.assertEqual(len({tuple(sorted(q)) for q in roots if q}), 3)
            self.assertTrue(all(not q or set(P) & q for q in roots))

    def test_prefix_and_answers(self):
        D = saved("digits")
        self.assertEqual((D["test"], D["legal"]), (601492, 112))
        cost, schedule, _, _ = D["best"]
        receipts = {}
        for bits in combinations(range(6), 3):
            word = [int(int(c) in bits) for c in schedule]
            for i, j in combinations(range(11), 2):
                k = tuple(word[:i] + word[i + 1 : j] + word[j + 1 :])
                receipts.setdefault(k, []).append(bits)
        weights = Counter()
        for seq in receipts.values():
            if len(set(seq)) == 1:
                weights[-1] += len(seq)
                continue
            self.assertEqual(len(set(seq)), 2)
            query = next(x for x in [0, 5] if len({x in b for b in seq}) > 1)
            weights[query] += len(seq)
        self.assertEqual(weights, {-1: 708, 0: 104, 5: 288})
        self.assertEqual(cost, weights[-1] + 3 * (weights[0] + weights[5]))
        self.assertEqual(cost, 1884)
        J = saved("jets")
        for t in J:
            a, b = ([r[1:4] for r in t["efficient"] if r[0] == m] for m in (0, 1))
            self.assertEqual(a, b)
        self.assertEqual(a, [[1, 0, 409], [2, 0, 406]])

    def test_common_protocol(self):
        from composition.fiftytwo.protocols import r

        for i in [1, 3, 4]:
            for d in (0, 1):
                self.assertEqual(r.bill(32 | (1 << i), d)[0][0], 72)
        for small, probes, rows, extra in saved("protocols"):
            self.assertFalse(any(t[2] for t in rows[2:]))
            if len(probes) == 2:
                self.assertTrue(
                    any(all(not p >> i & 1 for p in probes) for i in [1, 3, 4])
                )
                self.assertIsNone(extra)
            else:
                self.assertEqual([r[0] for r in extra], [21, 23])
            for worst, total, A, B, tree in [q[2] for q in rows[:2]] + (extra or []):
                for lengths in (A, B):
                    self.assertEqual(sum(Q(1, 2**l) for l in lengths), 1)
                costs = []
                limit = 5 if worst < 20 else 7
                for i in range(6):
                    if not (small | 32) >> i & 1:
                        continue
                    for e in range(2 * limit + 1):
                        t = tree
                        cost = 0
                        for j in range(limit):
                            if not t:
                                self.assertEqual(len(A), len(probes) + 1)
                                cost += A[-1]
                                break
                            addr, V = t
                            b = addr >> i & 1
                            ans = 2 if e == 2 * j + 1 else b ^ int(e == 2 * j)
                            cost += A[probes.index(addr)] + B[ans]
                            t = V[ans]
                        costs.append(cost)
                self.assertEqual((max(costs), sum(costs)), (worst, total))

    def test_erasures(self):
        a, b = saved("jones")["records"]
        self.assertEqual(a["fixed"]["first"], [[1, 8]])
        self.assertEqual((b["fixed"]["ties"], b["conditional"]["ties"]), (143, 296))
        for t in (a, b):
            self.assertEqual(t["adaptive"][0][0], 1)
            for key in ["fixed", "conditional"]:
                D = t[key]
                masks = D["obligations"]
                for panel in D["first"]:
                    M = sum(1 << j for j in panel)
                    self.assertTrue(all(q & M for q in masks))
                    for j in panel:
                        self.assertTrue(any(not q & (M ^ (1 << j)) for q in masks))

                # Test the lower bound without the panel enumeration.
                def cheaper(ms, k):
                    if not ms:
                        return True
                    if k == 0:
                        return False
                    mask = min(ms, key=int.bit_count)
                    while mask:
                        bit = mask & -mask
                        mask -= bit
                        if cheaper([q for q in ms if not q & bit], k - 1):
                            return True
                    return False

                self.assertFalse(cheaper(masks, D["minimum"] - 1))
        self.assertEqual(b["address_bits"], [27, 9])

    def test_held_decisions(self):
        learn = saved("learning")
        self.assertEqual(learn["incidence"][:2], [1280, 1096])
        self.assertEqual(
            [x[4][1][1] for x in learn["incidence"][-1][::2]], [9, 15, 29, 57]
        )
        counts = learn["perturbations"][0]
        self.assertTrue(all(sum(n for k, n in v) == 942 for side, d, v in counts))
        self.assertEqual(
            [sum(n for (gap, saving), n in v if saving) for _, _, v in counts],
            [0] * 9 + [4, 40, 53],
        )
        self.assertTrue(all(r[5] == r[6] and not r[9] for r in learn["packing"]))
        self.assertEqual(len(learn["packing"]), 20)
        for i, t in enumerate(learn["angles"]):
            self.assertEqual(t[2:4], ["4/5", "2/5"])
            self.assertEqual([r[-1] for r in t[4:]], ["-2", ["19/5", "24/5"][i], "0"])
        D = saved("rdic")
        self.assertEqual(D["rule"], [6, 5, 1])
        for _, q in D["held"]:
            x = q["rows"]
            self.assertEqual((q["pick"], q["new"]), (23, 36))
            self.assertEqual(x[23][2][:6], x[36][2][:6])
            self.assertTrue(x[23][2][6] < 5 <= x[36][2][6])
            self.assertEqual(x[23][-1] - 1, min(v[-1] for v in x))
            self.assertEqual(x[36][-1] + 2, q["base"])
        for u, z, t in saved("versions"):
            changes = 0
            for i, j, n, L in t:
                w = u.copy()
                w[i], w[j] = w[j], w[i]
                self.assertEqual(
                    sum(
                        (u[a] == u[b]) != (w[a] == w[b])
                        for a, b in combinations(range(8), 2)
                    ),
                    n,
                )
                self.assertGreaterEqual(n, 4)
                changes += any(a[-1] != b[-1] for a, b in zip(z, L))
            self.assertEqual(changes, 15 if len(t) == 20 else 10)

    def test_measurement_accounting(self):
        from composition.fiftytwo.exchange import forecast

        e = saved("exchange")
        for mode, groups in e.items():
            self.assertEqual(len(groups), 6)
            for _, cap, G, costs in groups:
                self.assertEqual(len(G), 28)
                self.assertEqual(list(map(forecast, G)), costs)
                self.assertTrue(all(k[12] <= cap and k[7] == k[8] for k in G))
                self.assertEqual(mode == "gated", sum(k[6] for k in G) == 0)
                for t, r in zip(G, costs):
                    # Only the unchosen pilot is billed in addition to the chosen scan.
                    self.assertEqual(
                        r[-1], r[3] + t[17] if r[1] else r[2] + t[9] + t[18]
                    )
        build, R = saved("display")
        self.assertEqual([x[0] for x in R], [1, 0])
        for _, fee, bills in R:
            self.assertEqual(len(bills), 288)
            self.assertEqual(bills, sorted(bills))
            self.assertTrue(all(v > 0 for row in bills for v in row))
            self.assertGreater(build + fee, 0)
        rows = saved("slopes")
        groups = [(11,), (12,), (8, 9, 10, 11), (8, 9, 10, 11, 12)]
        for widths, (esc, size, misses) in zip(
            groups,
            [
                (2326, 1043440, 16307),
                (0, 1115664, 17449),
                (2363, 920591, 14400),
                (51, 904975, 14178),
            ],
        ):
            for back in [False, True]:
                U = [r for r in rows if r[4] == back and tuple(r[3]) == widths]
                self.assertEqual(
                    [sum(v[j] for v in U) for j in [2, 6, 7, 8, 9]],
                    [363353, 25605, esc, size, misses],
                )
        z = dict(saved("steering"))
        for row in z.values():
            self.assertEqual(row["inspect"], row["checks"])
            self.assertEqual(row["direct"], 836352)
            self.assertLessEqual(row.get("skipped", 0), row["writes"])
        self.assertEqual(z[43]["skipped"], 689400)
        self.assertEqual(z["alternating"]["reentry"], 432)

    def test_fresh_cohorts(self):
        c = saved("cohorts")
        self.assertEqual([r[7] for r in c["owner"]], [0, 30])
        self.assertEqual([r[3][0] for r in c["owner"]], [2, 2])
        t = c["phylo"]
        self.assertEqual((len(t["chosen"]), t["training"], t["held"]), (26, 2789, 2))
        self.assertEqual(t["nni"], {"1": 7, "2": 921, "3": 2})
        self.assertEqual(t["leaf_exchange"]["0"], 7)
        q = saved("founders")
        self.assertEqual((q["starts"], q["shared_later"]), (40, 0))
        self.assertEqual([r[:3] for r in q["control"]], [r[:3] for r in q["fresh"]])
        self.assertEqual(q["keys_per_cohort"], [120] * 3)
        self.assertEqual([r[:3] for r in q["control"]], [r[:3] for r in q["repeat"]])
        self.assertTrue(
            {r[0] for r in q["rows"]}.isdisjoint(r[0] for r in q["repeat_rows"])
        )
        for _, _, _, totals, R in q["fresh"] + q["repeat"]:
            self.assertEqual(len(R), 40)
            self.assertEqual([sum(u) for u in zip(*(row[1:] for row in R))], totals)
            for _, x, y, z, net, alt, r, s in R:
                self.assertEqual(y, z)
                self.assertEqual((net, alt), (y * x - 1, z * x - 1 - y))
                self.assertEqual((net + r, alt + s), (max(0, x),) * 2)
        d = saved("meta")
        self.assertEqual((d["train"], d["distinct"]), (1517, [668, 28132]))
        self.assertEqual(sum(v for _, v in d["families"]), 41664)
        for cap, grid, pick, trials in d["prices"]:
            self.assertEqual(pick, max(grid, key=lambda x: x[1])[0])
            self.assertGreater(d["train"] * 36, cap)
            for (size, _, _), (hits, fee, used, *_), families in trials:
                self.assertLessEqual(used, size)
                self.assertEqual(fee, 36 * size)
                self.assertEqual(sum(v for k, v in families), hits)

    def test_permit_and_mixtures(self):
        z = saved("policies")
        for stride, base, rows, log in z["dates"]:
            self.assertEqual(len(rows), 24)
            self.assertEqual(base, sum(q[4] for q in rows))
            for fee, k, gate, cost, n, high, peak, trace in log:
                self.assertEqual(n, sum(t[1] for t in trace))
                self.assertEqual(cost, base - sum(t[-2] for t in trace))
                self.assertEqual(peak, max(t[-1] for t in trace))
                if gate == "bit":
                    self.assertLessEqual(high, k)
                last = 15
                for j, (q, v) in enumerate(zip(rows, trace, strict=True)):
                    ask = j < 6 and j % 3 < 2
                    p = v[2]
                    bill = (
                        q[-1][p - 6]
                        + fee * (last != p)
                        + int(v[1])
                        + int(ask and gate == "bit")
                    )
                    self.assertEqual([q[4] - bill, bill - min(q[-1])], v[-2:])
                    last = p
        A, B, base, results, covers, fair = z["lottery"]
        self.assertEqual((A, B), ([24, 512, 15], [16, 512, 15]))
        self.assertEqual(base, [1.0, 1.0])
        for n, S, p, c, g, y, trials in results:
            self.assertAlmostEqual(sum(p), 1)
            self.assertEqual(n, len(S))
            self.assertAlmostEqual(y, max(t[1] for t in trials))
            self.assertEqual(g < 1, n > 1)
        self.assertEqual([t[:2] for t in covers[:3]], [[3, 63], [4, 26], [4, 26]])
        self.assertEqual(covers[-1], 1)
        self.assertLess(fair[1][0], 1)

    def test_remaining_planes(self):
        D = saved("separation")
        dual = saved("dualcheck")
        for (w, n, counts, hist, end), (tag, classes, weights, E) in zip(
            D["branches"], dual, strict=True
        ):
            self.assertEqual(w, tag)
            self.assertEqual(sum(counts.values()), n)
            self.assertEqual(sum(t[1] for t in hist), n)
            self.assertEqual(sum(weights.values()), 385 if w == 444 else 2027025)
            self.assertEqual(len(E), 8 if w == 444 else 0)
            self.assertEqual(sorted(x[0] for x in end), sorted(E))
        L = D["local"]

        def det(v):
            x, y, z = v
            return z * (161 * x + 32 * y) - (5 * x + 2 * y) * (91 * x + 12 * y)

        self.assertEqual(det(L["target"]), -1300)
        self.assertTrue(all(not det(v) for v in L["columns"]))
        H = L["moments"]
        self.assertTrue(all(any(v) for v in H))
        for (i, j), s in zip([(0, 2), (1, 4), (7, 3), (6, 5)], (1, 1, -1, -1)):
            self.assertTrue(all(x * s == 2 * y for x, y in zip(H[i], H[j])))

    def test_full_slot_minors(self):
        from itertools import permutations
        from math import prod

        data = saved("separation")["orders"]
        self.assertEqual({tuple(t[0]) for t in data}, set(product((1, -1), repeat=4)))
        edges = [(0, 2), (1, 4), (7, 3), (6, 5)]
        for signs, S, d, records, degree in data:
            # Verify determinants at five integers. Degree is at most four.
            def det(rows, x, signs=signs):
                matrix = [
                    [
                        x * (-1) ** ((i & a).bit_count())
                        + s * (-1) ** ((i & b).bit_count())
                        for (a, b), s in zip(edges, signs)
                    ]
                    for i in rows
                ]
                return sum(
                    (-1) ** sum(p[i] > p[j] for i, j in combinations(range(4), 2))
                    * prod(matrix[j][p[j]] for j in range(4))
                    for p in permutations(range(4))
                )

            cert = [(S, d)]
            graph = [{i} for i in range(8)]
            for i, j, w in records:
                self.assertIn(i, S)
                self.assertNotIn(j, S)
                cert.append((sorted(set(S) - {i} | {j}), w))
                union = graph[i] | graph[j]
                for k in union:
                    graph[k] = union
            self.assertEqual(max(map(len, graph)), degree)
            self.assertGreaterEqual(degree, 6)
            for rows, w in cert:
                # A nonzero leading and lowest coefficient of absolute value
                # one leaves only +-1 among possible nonzero rational roots.
                self.assertEqual(abs(next(c for c in w if c)), 1)
                self.assertEqual(abs(w[-1]), 1)
                ratios = set()
                for x in (-2, -1, 0, 1, 2):
                    a = det(rows, x)
                    b = sum(c * x**i for i, c in enumerate(w))
                    if b:
                        self.assertTrue(a)
                        ratios.add(Q(a, b))
                    else:
                        self.assertFalse(a)
                self.assertEqual(len(ratios), 1)

    def test_interaction_under_swaps(self):
        # Reconstruct the full 80-term inputs directly from L. Do not divide
        # them into local reductions when computing the unrestricted prices.
        from composition.fiftytwo.robust import parts
        from test_composition50 import descendants

        U = past(50, "coupling")["stacks"][1][2][0][5]
        sh = (8, 3, 4)

        def price(t):
            return prices(sh, tuple(sorted(t)), 1, 2, (4, 4), (8, 8))

        for c, (active, bridge) in enumerate([(3, 2), (34, 8), (12, 20)]):
            rows = [[], []]
            for x, y, z in U:
                for side in (0, 1):
                    a, b = x, y
                    if side:
                        a ^= (x & 0b100100100100) >> 1
                        b ^= (y & 240) << 4
                    h = sum(
                        ((z >> (4 * j)) & 15) << (8 * j + 4 * side) for j in range(4)
                    )
                    rows[side].append((a << (12 * side), b, h))
            for idx, start in ((active, int(c == 2)), (bridge, 0)):
                x, y, z = rows[start][idx]
                w, yt, v = rows[1 - start][idx]
                self.assertEqual(y, yt)
                rows[start][idx] = (x, y, z ^ v)
                rows[1 - start][idx] = (w ^ x, y, v)
            T = sorted(rows[0] + rows[1])
            self.assertEqual(
                T, sorted(x for _, g in parts([0, 1], [(0, 1, c)]) for x in g)
            )
            self.assertEqual(tensor(sh, T), target(sh))
            self.assertEqual(price(T), [58, 56, 55])
            for i, j in product(range(2), repeat=2):
                copies = [r[:] for r in rows]
                for swap, k in ((i, active), (j, bridge)):
                    if swap:
                        copies[0][k], copies[1][k] = copies[1][k], copies[0][k]
                self.assertEqual(
                    [x + y for x, y in zip(*map(price, copies))], [59, 57, 56]
                )
            descendants.cache_clear()

    def test_edge_width(self):
        z = saved("robust")
        self.assertEqual(z["masks"], [273, 768, 49, 3123])
        self.assertEqual(sum(r[-1] for r in z["stars"]), 22456)
        self.assertEqual(len(z["templates"]), 24)
        for t, first, last, k, order in z["templates"]:
            self.assertEqual(sorted(order), t)
            for i, x in enumerate(order):
                self.assertLessEqual(
                    (first & reduce(or_, order[i:], last)).bit_count(), 6
                )
                first |= x
            self.assertLessEqual((first & last).bit_count(), 6)
        for sides, E, w, order, logs in z["graphs"]:
            sets = [
                {j for j, (a, b, c) in enumerate(E) if i in (a, b)}
                for i in range(len(sides))
            ]
            self.assertEqual(sorted(order), list(range(len(E))))

            def boundary(P, sets=sets):
                return sum(bool(g & P) and not g <= P for g in sets)

            self.assertEqual(
                max(boundary(set(order[:i])) for i in range(len(order) + 1)), w
            )
            # Try to break the claimed optimum at all shorter prefixes.
            P = {frozenset()}
            for _ in E:
                P = {
                    A | {i}
                    for A in P
                    for i in range(len(E))
                    if i not in A and boundary(A | {i}) < w
                }
            self.assertFalse(P)
            n = len(sides)
            self.assertEqual(
                [t[0] for t in logs], [29 * n, 28 * n, 27 * n + sum(sides)]
            )
            for _, bills in logs:
                for k, v in enumerate(bills, 1):
                    self.assertTrue(w + 1 <= v <= 12 * (w + 2) + k)

    def test_explicit_graphs(self):
        from composition.fiftytwo._torus import balanced, graph

        torus = saved("robust")["torus"]
        self.assertEqual(torus["orders"][-1], [32, 8192, 12288, 1037])
        self.assertEqual(torus["physical"][2], 8)
        self.assertEqual(
            torus["physical"][-1], [[n, [55, 56]] for n in (928, 896, 880)]
        )
        for m in [*range(4, 40), 63, 64, 65, 136, 137, 138, 4096, 4175]:
            side, edges = balanced(m)
            self.assertEqual(Counter(side), {0: m, 1: m})
            adj = [set() for _ in side]
            for a, b, c in edges:
                self.assertNotEqual(side[a], side[b])
                self.assertLess(a, b)
                self.assertIn(c, range(3))
                adj[a].add((b, c))
                adj[b].add((a, c))
            seen = {0}
            stack = [0]
            while stack:
                i = stack.pop()
                fresh = {v for v, c in adj[i]} - seen
                stack.extend(fresh)
                seen.update(fresh)
            self.assertEqual(len(seen), 2 * m)
            self.assertEqual(sum(map(len, adj)), 2 * len(edges))
            for row in adj:
                self.assertEqual(len(row), len({c for v, c in row}))
                self.assertEqual(len(row), len({v for v, c in row}))
        # Every two-colour cut on the base points through order three.
        for n in range(1, 4):
            N = n * n
            outer = [(a // 4, (b - 4 * N) // 4) for a, b, c in graph(n)[1] if c == 2]
            for mask in range(1 << N):
                a = mask.bit_count()
                cross = sum(((mask >> i) ^ (mask >> j)) & 1 for i, j in outer)
                self.assertGreaterEqual(25 * N * cross, 23 * a * (N - a))
        # Finished and untouched cannot touch. Charge minority plus mixed.
        for cycle in product(range(3), repeat=8):
            if any(abs(a - b) == 2 for a, b in zip(cycle, cycle[1:] + cycle[:1])):
                continue
            z = cycle.count(1)
            self.assertLessEqual(2 * (z + min(cycle.count(0), cycle.count(2))), 5 * z)
        self.assertLess(Q(7, 176), Q(1, 25))
        self.assertGreater((8 - Q(23, 25)) ** 2, 50)
        self.assertGreater(Q(23, 25) * (Q(1, 4) - Q(1, 625)), Q(5, 22))
        self.assertGreater((Q(1, 4) - Q(1, 625)) / 18, Q(5, 400))
        for n, h, v, count in torus["cones"]:
            self.assertEqual(count, 2 * (h + v))
            self.assertEqual(count, 2 * ((2 * ((n - 1) // 6) + 1) ** 2 - 1))

    def test_repeat_archive(self):
        from composition.fiftytwo._compare import stable

        repeat = ARCHIVE.with_name("campaign52_repeat")
        self.assertEqual(
            {p.stem for p in repeat.glob("*.json")},
            {"exchange", "display", "slopes", "rdic", "meta"},
        )
        for f in repeat.glob("*.json"):
            self.assertEqual(stable(f.stem, ARCHIVE), stable(f.stem, repeat), f.stem)
        for directory, expected in [(ARCHIVE, [138, 174]), (repeat, [111, 171])]:
            series = json.loads((directory / "exchange.json").read_text())
            self.assertTrue(
                all(not row[16] for _, _, rows, _ in series["gated"] for row in rows)
            )
            won = set()
            for seed, cap, _, costs in series["forced"]:
                direct, cached, pilot = (sum(r[j] for r in costs) for j in (2, 3, 4))
                self.assertGreater(pilot, direct)
                if direct > cached:
                    self.assertEqual(cap, 3072 * 1024)
                    won.add(seed)
            self.assertEqual(won, {52} if directory == ARCHIVE else {52, 1052})
            cost, rows = json.loads((directory / "display.json").read_text())
            self.assertEqual([x[0] for x in rows], [1, 0])
            for (_, loader, log), first in zip(rows, expected):
                gains = [x - y - cost - loader for x, y in log]
                self.assertEqual(
                    next(i + 1 for i, v in enumerate(gains) if v > 0), first
                )
                self.assertEqual(
                    max(i + 1 for i, v in enumerate(gains) if v <= 0), first - 1
                )

    def test_evidence_register(self):
        import re

        from composition.frontier import ROOT, check_disclosure, identifiers

        report = ROOT / "campaign52.md"
        check_disclosure(report)
        before = identifiers(ROOT / "campaign52_plan.md")
        self.assertEqual(len(before), 52)
        for doc in (report, ROOT / "campaign53_plan.md"):
            self.assertTrue(before <= identifiers(doc))
            evidence = set(
                re.findall(
                    r"\.\./artifacts/campaign52/([a-z][a-z0-9_]*)\.json",
                    doc.read_text(),
                )
            )
            self.assertEqual(evidence, set(PANELS))

    def test_base_paths(self):
        d = saved("guard")
        self.assertEqual(d["depth"], 12)
        self.assertEqual(sorted(map(int, d["tails"])), list(range(5, 72)))

        def trace(x, n):
            bits = ""
            for _ in range(n):
                b = x & 1
                bits += str(b)
                x = (3 * x + 1) // 2 if b else x // 2
            return bits, x

        for r, (B, C, start, peak) in d["tails"].items():
            # Lift the reference bits one at a time, independently of
            # the construction in guard, then replay both as integers.
            x = 0
            n = len(B)
            self.assertLessEqual(n, 12)
            for i, b in enumerate(B):
                if trace(x, i)[1] % 2 != int(b):
                    x += 1 << i
            x += 1 << n
            y = 3 * x + int(r)
            first, u = trace(x, n)
            second, v = trace(y, n)
            self.assertEqual((first, second, u), (B, C, v))
            self.assertEqual(B.count("1") - C.count("1"), 1)
            q = M = Q(1)
            for b in map(int, B[::-1]):
                q = (2 * q + b) / 3**b
                M = max(M, q)
            self.assertLessEqual(9 * q, 8 * (int(r) + 1) - 6)
            self.assertLessEqual(M, 70)
            self.assertEqual((q, M), (Q(start), Q(peak)))
        # A second predecessor check builds all words over odd gaps.
        from itertools import combinations_with_replacement

        exact = []
        for l in (3, 4):
            for e in range(1, 3 ** (l - 1) + 1):
                # q>=1 and q never falls below q0*(2/3)^l.
                # A word with t zeros has final q>=q0*2^t*(2/3)^l.
                extra = 0
                while (3**l - e) * 2 ** (extra + l) < 71 * 3**l:
                    extra += 1
                for t in range(extra):
                    for zeros in combinations_with_replacement(range(l), t):
                        word = "".join("0" * zeros.count(i) + "1" for i in range(l))
                        q = M = Q(3**l - e)
                        a = e
                        for b in map(int, word):
                            v, m = divmod(2 * a - b, 3**b)
                            if m:
                                break
                            a = v
                            q = (2 * q + b) / 3**b
                            M = max(q, M)
                        else:
                            if M < 71:
                                exact.append([l, e, M, word])
        self.assertEqual(exact, d["predecessors"])

    def test_sharp_guard(self):
        g = saved("guard")

        def route(x, n):
            out = [(x, 0)]
            for i in range(n):
                y, j = out[i]
                out.append(((3 * y + 1) // 2 if y & 1 else y // 2, j + (y & 1)))
            return out

        for k, u, v, n, _steps, _record, _q, _m, price, excess in g["meetings"]:
            x, y = route(int(u), n), route(int(v), n)
            self.assertGreater(int(u), int(v))
            self.assertEqual(x[-1], y[-1])
            last = max(
                i
                for i, ((a, j), (b, h)) in enumerate(zip(x, y))
                if b * 3 ** max(0, j - h) < a * 3 ** max(0, h - j)
            )
            self.assertEqual(last, 6)
            (a, j), (b, h) = x[last], y[last]
            self.assertEqual((j - h, a - 27 * b), (3, 8))
            z = peak = Q(1)
            for v, _ in x[-2::-1]:
                z = (2 * z + (v & 1)) / (3 if v & 1 else 1)
                peak = max(peak, z)
            self.assertEqual((peak, peak - 70), (Q(price), Q(excess)))
            self.assertLessEqual(n, 63 * k + 23)
            self.assertTrue(0 < peak - 70 <= Q(23552, 243) * Q(8, 9) ** k)
            if peak < 71:
                t = next(i for i, (v, _) in enumerate(y[last:]) if not v % 2)
                self.assertGreaterEqual(peak - 70, 96 * Q(2, 3) ** t)
        self.assertEqual(
            saved("histories")["sharp"],
            {
                "hit1": 37698,
                "hit2": 226,
                "outside": 4237,
                "true": 19790,
                "local": 6640,
                "negative": 26677,
            },
        )

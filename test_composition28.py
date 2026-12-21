"""Finite witness, price, and handoff checks for the continuation of XXVII."""

import json
import unittest
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import gcd

from composition.campaign28 import ARCHIVE, PANELS, render
from composition.twentyeight import (
    comparisons,
    compiler,
    execution,
    knots,
    primes,
    reliable,
)
from composition.twentyeight.common import XXIV
from composition.twentyeight.common import get as prior
from composition.twentyeight.lifts import vertices
from composition.twentyseven.fold import BITS, intersections
from composition.twentysix.knots import histories, matrix, observe


def get(name):
    return prior(name, ARCHIVE)


class Archive(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(len(set(PANELS)), len(PANELS))
        self.assertEqual(
            {p.stem for p in ARCHIVE.glob("*.json")},
            set(PANELS) | {s + "-seconds" for s in PANELS},
        )
        for name in PANELS:
            with self.subTest(panel=name):
                self.assertGreater(get(name + "-seconds")["total"], 0)
                data = get(name)
                self.assertTrue(data)
                self.assertEqual(json.loads(render(data)), data)

    def test_lifts(self):
        menu = get("paired")
        price = get("lifts")
        self.assertEqual(len(menu["masks"]), 17)
        self.assertEqual(len(menu["cuts"]), 48)
        self.assertEqual(len(price["scores"]), 37)
        self.assertEqual(price["vertices"], vertices(price["scores"]))
        self.assertEqual(price["scores"][-1], [14, 24, 209])
        for a, b, c, path in menu["frontier"]:
            installed = []
            total = 0
            for cut, i in zip(menu["cuts"], path, strict=True):
                masks, cost, ops, dets = cut["prices"][i]
                self.assertEqual(cost, sum(1 + m.bit_count() for j, y, m, s in ops))
                self.assertTrue(all(gcd(x, 6) == 1 for x in dets))
                installed.extend(masks)
                total += cost
            self.assertEqual((len(set(installed)), len(installed), total), (a, b, c))
        for x, y, z, ties in price["vertices"]:
            costs = [
                i * Fraction(x) + j * Fraction(y) + k for i, j, k in price["scores"]
            ]
            self.assertEqual(min(costs), Fraction(z))
            self.assertEqual(ties, [i for i, t in enumerate(costs) if t == min(costs)])

    def test_transport(self):
        p = get("transport")
        self.assertEqual(p["controls"], [345, 49])
        totals = Counter()
        for key, r in p["results"]:
            support = 0
            coverage = 0
            for h, x, y in r["pairs"]:
                coverage |= h
                self.assertTrue(x and y and x != y)
                support |= x | y
            self.assertEqual(coverage, (1 << len(r["labels"])) - 1)
            self.assertEqual(support.bit_count(), r["cost"])
            totals.update(old=r["prior"][1], new=r["cost"])
        self.assertEqual(totals, dict(old=92, new=53))

    def test_known_pair(self):
        cells = prior("dispatch", XXIV)["cells"]
        p = get("fold")
        self.assertEqual(len(p["pairs"]), 81)
        for (b, c, static, n, extra, groups), (d, e, l, *_) in zip(
            p["pairs"], p["one_refill"], strict=True
        ):
            self.assertEqual((b, c), (d, e))
            self.assertLessEqual(l, n)
            self.assertEqual(static, n)
            addr = {x: i for i, g in enumerate(groups) for x in g}
            self.assertEqual(sorted(addr), list(range(512)))
            for i, g in enumerate(groups):
                self.assertTrue(all(intersections(g, cells)))
                self.assertEqual(len({addr[x | b] for x in g}), 1)
                for x in g:
                    t = addr[x | b]
                    self.assertIn(x | b | c, groups[addr[max(groups[t]) | c]])
                    if x == x | b | c:
                        self.assertEqual(max(g), x)
                        for h in BITS:
                            self.assertEqual(max(groups[addr[x | h]]), x | h)

    def test_dispatch(self):
        d = get("dispatch")
        self.assertEqual([r[1] for r in d["results"]], [2, 4, 5])
        for _, n, _, rows in d["results"]:
            for k, width, bill, parts in rows:
                self.assertEqual(len(parts), k)
                self.assertEqual(sum(parts), 1023)
                self.assertTrue(all(not i & j for i, j in combinations(parts, 2)))
                self.assertEqual(width, 512)

    def test_avoidance(self):
        p = get("angles")
        self.assertEqual(p["control"], 175)
        self.assertEqual(
            sum(
                n
                for r in p["runs"]
                for (i, j, t), n in r["tally"]
                if i == j == 0 and t > 0
            ),
            8,
        )
        self.assertFalse(
            any((i or j) and t == 0 for r in p["runs"] for (i, j, t), n in r["tally"])
        )

    def test_late_sources(self):
        for name, r in get("targets").items():
            self.assertEqual(len(r["residuals"]), 101 if name == "action" else 1057)
            used = set()
            for c, row in zip(r["static"], r["rows"], strict=True):
                for a, t in row:
                    self.assertNotIn((tuple(a), c), used)
                    used.add((tuple(a), c))
            self.assertEqual(max(r["static"]) + 1, r["late"])
            for cap, n, blocks in r["pre"]:
                self.assertEqual(len(blocks), n)
                self.assertEqual(sum(m for _, m in blocks), (1 << len(r["rows"])) - 1)
                for a, m in blocks:
                    self.assertLessEqual(m.bit_count(), cap)
                    self.assertTrue(
                        all(
                            any(x == a for x, j in row)
                            for i, row in enumerate(r["rows"])
                            if m >> i & 1
                        )
                    )

    def test_periods_and_storage(self):
        p = [v for r in get("rotations") for key, goal, v in r]
        self.assertEqual(Counter(t[0] for t in p), {2: 188, 3: 4})
        b = get("boxes")
        self.assertEqual((len(b["rows"]), b["control"]), (84, 17824528))
        for *_, r in b["rows"]:
            a, c, d, e, f, g = r["peak"]
            self.assertEqual([a, c, e], [1600, 1632, 1616])
            self.assertTrue(a <= d <= f <= g and d <= c)
            self.assertEqual(
                max(pool + extra for _, pool, _, _, extra in r["trace"]), d
            )


class Prices(unittest.TestCase):
    def test_profiles(self):
        r = get("variations")
        self.assertEqual(r["count"], 8002)
        self.assertEqual(
            [[t["increment"] for t in s] for s in r["crossed"]],
            [[360, 157], [360, 360]],
        )
        self.assertEqual([dict(h)[32] for h, _ in r["flags"]], [5, 8])

    def test_jones(self):
        q = get("finish")
        self.assertEqual(q["budget"], 128)
        self.assertEqual([r["edit"] for r in q["results"]], [0, 1, 2, 3, 4, 6, 7])
        missing = {(r["edit"], tuple(v)) for r in q["results"] for v in r["unresolved"]}
        self.assertEqual(len(missing), 6)
        self.assertFalse(any(r["counts"] for r in q["results"]))
        for i, v, p, w, found in get("closure")["results"]:
            missing.remove((i, tuple(v)))
            self.assertFalse(w[-1] or found)
        self.assertFalse(missing)
        for name in ("residual", "last"):
            self.assertFalse(
                any(r["counts"] or r["unresolved"] for r in get(name)["results"])
            )
        self.assertEqual(
            [v[0] for v in get("equality")["controls"]], prior("equality")["trials"]
        )
        for (w, ok, prices), fees, rows in get("equality")["controls"]:
            self.assertTrue(ok)
            self.assertEqual(rows[1], [1, *w])
            self.assertEqual(sum(w) + 128, 431)
            self.assertEqual([r[2] for r in fees], [0, 0, 92852, 301])
        self.assertEqual(Counter(get("fibres")["labels"]).most_common()[0][1], 9)

    def test_inverse(self):
        for x, y in product(compiler.steps, repeat=2):
            # Compute the six columns of the inverse by undoing in reverse order.
            forms = set()
            for r in compiler.units:
                v = r
                for i, j, s in (y, x):
                    v = compiler.shear((i, j, -s), v)
                self.assertEqual(compiler.shear(y, compiler.shear(x, v)), r)
                forms.add(compiler.p.orient(v))
            self.assertEqual(set(compiler.inverse(x, y)), forms - compiler.units)
        r = get("compiler")
        self.assertEqual(sum(n for k, n in r["hist"]), 2592 * 3600)
        self.assertTrue(all(t < 0 or t == b for (b, _, _, t, _), n in r["hist"]))

    def test_reload(self):
        r = get("horizon")
        self.assertEqual(len(r["rows"]), 576)
        self.assertTrue(
            all(hit and len(set(seq)) == len(seq) for _, _, hit, seq in r["rows"])
        )
        self.assertEqual(r["hist"], [[[17, 1, 0], 864], [[18, 2, 1], 1728]])
        self.assertEqual(len(get("steering")["cold"]["prices"]), 44424)

    def test_cache(self):
        data = get("comparisons")
        self.assertEqual(data["control"], [198400, 1540224])
        for r in data["runs"]:
            for j, menu in enumerate(r["prices"]):
                rows = r["rows"][8 * j : 8 * j + 8]
                for cap, choices in enumerate(menu, 1):
                    for field, (price, trace) in enumerate(choices, 5):
                        held = set()
                        bill = 0
                        for row, (hit, after) in zip(rows, trace, strict=True):
                            key = row[3] if row[3] >= 0 else row[2]
                            self.assertEqual(hit, int(key in held))
                            self.assertTrue(
                                key in after
                                and set(after) <= held | {key}
                                and len(after) <= cap
                            )
                            bill += (1 - hit) * row[4][field]
                            held = set(after)
                        self.assertEqual(bill, price)
                        self.assertEqual(comparisons.memo(rows, cap, field)[0], price)

    def test_calendars(self):
        p = get("execution")
        self.assertEqual(len(p["streams"]), 24)
        for k, t in p["policies"].items():
            for j, h in enumerate([0, *range(18, 25)]):
                v = [execution.score(r, t, h or r["end"]) for r in p["streams"]]
                self.assertEqual(list(map(sum, zip(*v))), p["results"][k][j])

    def test_initial_order(self):
        data = get("stay")
        self.assertEqual([r[2:4] for r in data["4"]["held"]], [[3, 23], [3, 19]])
        self.assertEqual([r[2:] for r in data["5"]["held"]], [[0, 0, 0], [1, 1, 0]])
        self.assertEqual([r[0] for r in data["5"]["training"] if r[1]], [1328])

    def test_windows(self):
        for d, r in get("primes").items():
            held = [t for t in get("windows") if str(t["degree"]) == d]
            self.assertEqual([t["start"] for t in held], [1552, 1584])
            for q, v in zip(
                [r["old"][2], r["fixed"][2], r["training"][-1][2]],
                r["held"],
                strict=True,
            ):
                self.assertEqual(
                    json.loads(json.dumps([primes.replay(t, q) for t in held])), v
                )


class Search(unittest.TestCase):
    def test_projection(self):
        p = get("matrix")
        self.assertEqual(sum(t[2][0] for t in p), 1113210)
        self.assertEqual(len(p), 18)
        self.assertEqual(sum(bool(t[-1]) for t in p), 9)
        self.assertEqual(sum(len(t[-1]) for t in p), get("retained")["passed"])
        for _, m, counts, work, rows in p:
            for rem, x, y in rows:
                self.assertEqual(rem.bit_count(), 2)
                self.assertEqual(len({0, rem & x, rem & y}), 3)
        seen = set()
        for k, m, choices, rows in get("outer"):
            for mask, i, x, ok, n, fresh, *edges in rows:
                for a, j, h in zip(*[iter(edges)] * 3, strict=True):
                    seen.add((k, m, i, x, a, j, h))
        self.assertEqual(len(seen), get("check")["distinct"])

    def test_basis_changes(self):
        p = get("double")
        self.assertFalse(p["small"] or p["hits"])
        self.assertEqual(p["control"], [42340, 1828])
        self.assertEqual(sum(n for k, n in p["sizes"]), 144345)
        hist = Counter()
        for k, key, size, rows in p["records"]:
            for i, j, h, a, b, d, mode, n, *_ in rows:
                hist[size, n, int(bool({i, j} & {a, b}))] += 1
        self.assertEqual(sorted(hist.items()), [(tuple(k), n) for k, n in p["sizes"]])

    def test_windows(self):
        p = get("ledger")
        old = prior("ledger")
        self.assertEqual(old["open9"] - p["open9"], 2616)
        self.assertEqual(p["open8"], 1043)
        self.assertEqual(sum(map(len, p["sampled_open9"].values())), 5772)
        self.assertEqual(p["nine"]["fresh"] + 5211 - 2616, 5772)
        for k, v in get("outside").items():
            for _, n, h, b, _ in v:
                self.assertTrue(h == b and (not h or 2 * h == n + 1))

    def test_knot_decoders(self):
        p = get("knots")
        self.assertEqual(
            [sum(map(len, p["words"])), max(map(len, p["words"])), len(p["proofs"])],
            [36, 6, 35],
        )
        actions = list(map(matrix, p["words"]))
        four = list(map(matrix, get("adaptive")["words"]))
        for _, x in histories(2):
            v = observe(x, actions)
            for i, j in combinations(range(7), 2):
                bad = list(v)
                bad[i] = 0
                bad[j] += 4
                self.assertEqual(knots.correct(bad, actions), x)
            z = observe(x, four)
            for i in range(4):
                bad = list(z)
                bad[i] += 2
                w, decoder = reliable.ask(bad)
                self.assertEqual(decoder[observe(x, [matrix(w)])[0]], x)

    def test_covers_and_queues(self):
        p = get("odd")
        self.assertEqual(p["bill"], 2823)
        self.assertEqual(
            len({x for t in p["pairs"] for x in t}), p["vertices"] - p["middle"]
        )
        q = get("probes")["joint"]
        self.assertEqual([q[k]["unit"]["bill"] for k in ("pops", "keyed")], [84, 85])
        self.assertEqual(q["unit"][1], 36802)
        self.assertEqual(get("search")["restoration"]["3"], 10)


if __name__ == "__main__":
    unittest.main()

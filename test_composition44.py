"""Audit XLIV witnesses using the signed programs and the earlier inputs."""

import unittest
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import comb

from composition.campaign44 import ARCHIVE, PANELS, render, run
from composition.fortyfour.common import get


def data(name):
    return get(name, ARCHIVE)


class Campaign44(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(set(PANELS), {p.stem for p in ARCHIVE.glob("*.json")})
        for name in PANELS:
            self.assertEqual(
                (ARCHIVE / (name + ".json")).read_text(), render(data(name)) + "\n"
            )

    def test_schedules(self):
        from composition.fortyfour.compiler import c, check_shear, pairs
        from composition.fortyfour.shears import explicit
        from composition.fortythree.transports import peak
        from composition.thirtyfour.compiler import model

        def replay(plan, logs):
            ops, full, _, uses = model(plan, 0)
            for cap, log in zip((14, 15), logs, strict=True):
                n, ban, bill, _, _, proof = log[-1]
                self.assertEqual([x[0] for x in log], list(range(17 - cap, n + 1)))
                self.assertTrue(all(not q[-1] and q[2] == bill for q in log[:-1]))
                if not proof:
                    self.assertGreaterEqual(bill, 999)
                    continue
                support, out, steps = proof
                c.replay(plan, [i for i, m in steps])
                self.assertFalse(support & ban)
                left = full

                def live():
                    return sum(
                        x for x, u in uses.items() if not x & left and u & (left | 1)
                    )

                active = live()
                self.assertFalse(out & ~active)
                self.assertLessEqual((active & ~out).bit_count(), cap)
                opened = paid = out.bit_count()
                union = out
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
                    union |= m
                    out = m
                self.assertEqual((left, union, opened, paid), (0, support, n, bill))

        base = next(iter(c.schedules()))[2]
        panel = data("compiler")
        self.assertEqual(len(panel), 230)
        for (a, b, t), (x, y, changes, z) in zip(pairs(base), panel, strict=True):
            self.assertEqual([a, b, check_shear(base, a, b)], [x, y, changes])
            self.assertEqual(peak(t)[-1], 0)
            replay(t, [log for test, log in z])
        for i, a, b, logs in data("shears"):
            self.assertEqual(panel[i][:2], [a, b])
            replay(explicit(base, a, b), logs)

    def test_disclosure(self):
        z = data("disclosure")
        h = get("harmonics")
        for (a, b, r, n, _), top, (pred, bad) in zip(
            h["roots"], h["maxima"], z["harmonics"][0], strict=True
        ):
            self.assertEqual(pred, top)
            self.assertEqual((r | a | b).bit_count(), 6)
            self.assertEqual(1 << (top ^ r).bit_count(), n)
            self.assertEqual(len(bad) + (top ^ r).bit_count(), 30)
            self.assertTrue(all(max(cost) > 13 and not top >> j & 1 for j, cost in bad))
        for expected, (log, size) in zip([14, 13], z["digits"], strict=True):
            n, _, s, *order = log[-1]
            self.assertEqual(len(order), expected)
            self.assertEqual(n + bool(s), 14)
            seen = set()
            for word in combinations(range(6), 3):
                stream = [int(k in word) for k in order]
                if s:
                    stream.insert(s, 2)
                retained = {
                    tuple(v for i, v in enumerate(stream) if i not in lost)
                    for lost in combinations(
                        [i for i, x in enumerate(stream) if x != 2], 2
                    )
                }
                self.assertTrue(seen.isdisjoint(retained))
                seen.update(retained)
            self.assertEqual(len(seen), size)

    def test_lifts(self):
        from composition.twentyeight.double import tensor

        old = get("eleventh")
        self.assertEqual(len(data("lift")), 18)
        for i, a, v, move, (hist, mask, terms) in data("lift"):
            self.assertEqual(sum(hist), 1 << 14)
            self.assertEqual(hist[0], 0)
            self.assertGreater(hist[1], 0)
            self.assertEqual(len(terms), 15)
            self.assertEqual(terms[-1][a], v)
            self.assertEqual(tensor(terms), tensor(old["walks"][i][2]))
        for i, count, failed, rows in data("matrix"):
            self.assertEqual(sum(r[-1] for r in rows), count)
            self.assertEqual(sum(r[-1] for r in rows if any(r[4:9:2])), failed)
            self.assertEqual(len({tuple(r[:3]) for r in rows}), len(rows))

    def test_geometry(self):
        from composition.fortyfour.boundary import pascal, rival, walsh

        z = data("boundary")
        for k, f in [("walsh", walsh), ("rival", rival)]:
            self.assertEqual(render(f()), render(z[k]))
        self.assertEqual(pascal(False)["combined"], 90)
        self.assertGreater(
            Fraction(z["pascal"]["smallest_margin_lower"]), Fraction(9, 10000)
        )
        self.assertEqual(data("triples")["multiplication"], [5, 272, 56])
        a, b, c, g = data("triples")["walsh"][0][-1]
        for x in (a, b, c):
            for i, j, k, l in product(range(4), repeat=4):
                self.assertEqual(
                    x[4 * i + j] * x[4 * k + l], x[4 * i + l] * x[4 * k + j]
                )
        self.assertEqual(
            [sum(v) for v in zip(a, b, c, g)],
            [(-1) ** ((i & j).bit_count()) for i, j in product(range(4), repeat=2)],
        )
        self.assertEqual([abs(x) for x in g if x], [4])
        for stop, bound, counts, rows, log in data("rival")[:10]:
            for s, p in zip((-1, 1), rows):
                expected = [
                    [3 * (16384 * t - s), 3 * (24576 * t - s), 24, 22]
                    for t in range(int(stop or s == 1), 6)
                    if 3 * (24576 * t - s) < bound
                ]
                self.assertEqual(p, expected)

    def test_questions(self):
        old = [r["trees"] for r in get("pins").values()]
        z = data("pins")
        for k, panels, n in [
            ("original", old, 4),
            ("other", z["trees"], 4),
            ("both", old + z["trees"], 6),
        ]:
            questions = z[k][0]
            self.assertEqual(len(questions), n)
            for g in panels:
                self.assertEqual(
                    len({tuple(q in v for q in questions) for _, v, _ in g}), len(g)
                )
            # Independently cover all pairs with at most n-1 probes.
            diffs = [
                set(x[1]) ^ set(y[1]) for g in panels for x, y in combinations(g, 2)
            ]

            def cover(d, k):
                if not d:
                    return True
                return k > 0 and any(
                    cover([s for s in d if i not in s], k - 1) for i in min(d, key=len)
                )

            self.assertFalse(cover(diffs, n - 1))

    def test_controls(self):
        for name in ("wires", "phase", "knots", "witness", "cohorts", "menus", "jets"):
            with self.subTest(name=name):
                self.assertEqual(render(run(name, {})), render(data(name)))
        self.assertEqual(sum(n for _, n in data("wires")["addresses"]), comb(15, 5))
        for orders, n, _, _, k, checks, _, hist, fees in data("links")[-1]:
            self.assertEqual((len(orders), n, k, checks), (16, 382, 7, [[508, 201]]))
            self.assertEqual(hist, [[[1, 181]]])
            self.assertEqual(fees[:2], [[16, 65535], [7, 508]])
        for _, n, c, rows in data("search"):
            R, k, counts, (bill, sites, assign) = rows[0]
            self.assertEqual(k, n // 3)
            self.assertEqual(Counter(i for i, j in assign), {i: k for i in range(3)})
            self.assertEqual(len(set(j for i, j in assign)), 3 * k)

    def test_exact_bounds(self):
        z = data("displacement")
        self.assertEqual(z["total"], sum(comb(31 - i, i) for i in range(16)))
        self.assertEqual(sum(r[3] for r in z["prices"]), z["total"])
        self.assertEqual(min(z["prices"]), z["best"][:4])
        self.assertEqual(z["raw"], 141)
        self.assertEqual(data("boxes")["best"][:2], [111, 109])
        for _, rows in data("cores"):
            for small, big, plans in rows:
                self.assertEqual(small ^ big, 32)
                for depth, losses, core in plans:
                    self.assertEqual(core, [0])
                    self.assertTrue(all(0 in g and 1 in g for a, g in losses))
        panel = data("transport")
        self.assertEqual([len(g) for k, g in panel["local"]], [9, 233])
        self.assertEqual([len(keys) for keys, n, z in panel["common"] if z], [2, 2])
        for keys, n, z in panel["common"]:
            if z:
                self.assertEqual(len(set([0, *z])), 3)
        for t, price in enumerate(data("fox")):
            best, group, proof, (_, _, rows) = price
            self.assertEqual(len(group), len(rows))
            self.assertEqual(
                sum(Fraction(x[0]) < Fraction(best) for x in rows), (12, 24)[t]
            )
        z = data("jones")["results"]
        self.assertEqual(sum(q["memo"][3] for q in z), 2092)
        for q in z:
            v = q["memo"]
            self.assertEqual((v[3], v[6], v[7], v[8]), (v[-1], v[-1], 0, v[5]))

    def test_experiments(self):
        for name in ("learning", "transport", "cores", "displacement"):
            with self.subTest(name=name):
                self.assertEqual(render(run(name, {})), render(data(name)))
        z = data("paths")
        for mode, expected in [("inherit", [1426, 1425]), ("via", [1743, 1727])]:
            self.assertEqual(len(z[mode]), 12)
            for i, j, x, y in z[mode]:
                self.assertEqual([x[0], y[0]], expected)
        for i, program in data("smooth"):
            for probes in program:
                self.assertEqual([r[0] for r in probes if r[3] is not None], [6, 12])
                self.assertEqual([r[5] for r in probes[-2:]], [0, 0])
        for mask, c, bills in data("phase"):
            self.assertEqual(len({p[0] for p in bills}), 1)
        for i, mask, point, v, delta, count in data("jets"):
            self.assertEqual(v[1:], [v[1]] * 3)
            self.assertEqual(v[0] - v[1], delta)
        for k, r in data("links")[:4]:
            self.assertEqual({tuple(t[0]) for q in r for t in q[2]}, {(19, 20, 26, 24)})
        for tag, i, budget, rows in data("exchange"):
            for r in rows:
                if r[3]:
                    for *_, p in r[3][-2:]:
                        self.assertTrue(all(a != b for a, b in zip(p, p[2:])))

    def test_graph_charges(self):
        from composition.fortyfour.rdic import verify_gap

        for address, (_, optimized) in data("rdic"):
            _, width, bill, local, stats, rows = optimized
            gaps = [q for q in rows if q[3] > q[4]]
            self.assertEqual(len(gaps), 7)
            self.assertEqual(sum(q[3] - q[4] for q in gaps), bill - local)
            self.assertEqual(bill - local, 13)
            for row in gaps:
                self.assertGreater(verify_gap(row)[1], 0)

    def test_register_links(self):
        import re

        for doc in ("campaign44.md", "campaign45_plan.md"):
            path = ARCHIVE.parents[1] / "composition" / doc
            links = re.findall(
                r"\(\.\./artifacts/campaign44/(\w+)\.json\)", path.read_text()
            )
            self.assertEqual(set(links), set(PANELS))

"""Campaign XXXIV. Check certificates using only the archived public inputs."""

from itertools import combinations
from fractions import Fraction
import unittest

from composition.campaign34 import ARCHIVE, PANELS, render, run
from composition.thirtyfour.common import get, past


def data(name):
    return get(name, ARCHIVE)


class Campaign34(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(
            set(PANELS) | {"metasearch_pilot"}, {p.stem for p in ARCHIVE.glob("*.json")}
        )
        for panel in PANELS:
            self.assertEqual(
                (ARCHIVE / (panel + ".json")).read_text(),
                render(data(panel)) + "\n",
                panel,
            )

    def test_delay_induction(self):
        # Independent check with exact geometric tail and integer floors
        # on each exponent. No search routine or floats in this proof.
        S = 10**15
        rows = [q for _, _, _, q in data("blocks") if q] + [
            q for q in data("delay")["rows"] if q
        ]
        self.assertTrue(any(q["rate"] == 12650 for q in rows))
        self.assertLess(12650**14, 27 * 10000**14)
        for q in rows:
            rate = Fraction(10000, q["rate"])
            coeff = [-(-(S * rate ** (t + 1)) // 1) for t in range(1, 151)]
            tail = -(-(S * rate**152 / (1 - rate)) // 1)
            w = dict(q["weights"])
            h = w
            m = q["m"]
            self.assertEqual(min(w.values()), S)
            self.assertEqual(len(q["peaks"]), q["n"])
            for peak in q["peaks"]:
                self.assertEqual(max(h.values()), peak)
                new = {}
                for y in range(3 * m):
                    if y % 3 == 0:
                        continue
                    a = y
                    value = tail * peak
                    for c in coeff:
                        a = (2 * a) % (3 * m)
                        if a % 3 == 1 and a // 3 % 3:
                            value += c * h[a // 3]
                    new[y] = (value + S - 1) // S
                h = new
                m *= 3
            self.assertTrue(all(v <= w[y % q["m"]] for y, v in h.items()))

    def test_named_packing(self):
        r = data("readers")["readers"]
        fixed = set(r["fixed"])
        cut = sum(r["children"])
        self.assertEqual(cut.bit_count(), 95)
        self.assertEqual(len(r["children"]), 18)
        for w, trees in r["packs"]:
            seen = set()
            for prices, path in trees:
                self.assertEqual(
                    w, [j + 1 for j, t in enumerate(prices) if t == min(prices)]
                )
                name = set(path) | fixed
                self.assertEqual(len(name), 94)
                self.assertEqual(path[-1], cut)
                self.assertFalse(name.intersection(r["ban"]))
                self.assertTrue(name.issuperset(r["must"]))
                self.assertTrue(
                    all(u & v in (0, u, v) for u, v in combinations(name, 2))
                )
                self.assertFalse(seen.intersection(path))
                seen.update(path[:-1])
        a, b = r["packs"][:2]
        self.assertNotEqual(a[0], b[0])
        self.assertEqual(min(len(a[1]), len(b[1])), 80)

    def test_cap_16_by_direct_liveness(self):
        from composition.thirtythree.compiler import schedules

        r = data("compiler")
        self.assertEqual(r["usage"], dict.fromkeys("0123", 36))
        for (tag, cut, plan), (_, _, i, arms) in zip(
            schedules(), r["rows"], strict=True
        ):
            layers, dead = r["certificates"][i]
            ops = {j: {abs(a), abs(b)} for j, (_, a, b) in enumerate(plan["ops"], 19)}
            ends = set(map(abs, plan["outputs"]))

            def width(left):
                return len((ends.union(*(ops[t] for t in left)) - left) - {0})

            expected = {0}
            traps = {}
            for level in layers:
                self.assertEqual(sorted(expected), level)
                expected = set()
                for s in level:
                    left = {j for j in ops if not (s >> j) & 1}
                    self.assertLessEqual(width(left), 16)
                    ready = sorted(
                        t
                        for t in left
                        if not ops[t] & left and (t <= cut or min(left) > cut)
                    )
                    step = [s | 1 << j for j in ready if width(left - {j}) <= 16]
                    if not step:
                        traps[s] = ready
                    expected.update(step)
            self.assertFalse(expected)
            self.assertEqual(dict(dead), traps)
            self.assertEqual(len(dead), 11)
            for cap, visits, builds, order in arms:
                self.assertEqual(sorted(order), list(ops))
                self.assertEqual(
                    cap, max(width(set(order[j:])) for j in range(len(order)))
                )
        self.assertEqual(len(r["faces"]), 118)
        self.assertTrue(all(q[0] is None for q in r["impossible"]))

    def test_private_reader_replay(self):
        panel = data("packing")
        self.assertEqual(
            [(t, bool(v["parts"])) for t, v in panel["tests"]],
            [(10, False), (11, False), (12, True)],
        )
        budget, v = panel["tests"][-1]
        self.assertEqual(sorted(sum(v["parts"], [])), list(range(34)))

        def replay(x, fault, tree, paid):
            self.assertLessEqual(paid, budget)
            if len(tree) == 1:
                self.assertTrue(tree[0] & panel["goals"][1][x])
                return
            j = 1 + int(not (panel["probes"][6 + tree[0]] >> x & 1))
            replay(x, fault, tree[j], paid + 1)
            if fault:
                replay(x, False, tree[3 - j], paid + 1)

        for g, tree in zip(v["parts"], v["trees"], strict=True):
            for i in g:
                c, s, d = panel["rows"][i]
                for x in range((c | s).bit_length()):
                    if (c | s) >> x & 1:
                        replay(x, c >> x & 1, tree, d + 1)

    def test_physical_ambiguity(self):
        from composition.thirtytwo.rays import f, extra

        panel = data("fox")
        u, y, w, z, q = panel["witness"]
        self.assertGreater(min(u + y + w + z), 0)
        self.assertEqual(
            q,
            [
                sum(
                    u[a - 1] * y[b - 1] - w[a - 1] * z[b - 1]
                    for a, b in {(i, j), (j, i)}
                )
                for i, j in f.x.f.MONOMIALS
            ],
        )
        self.assertEqual(len(panel["failures"]), 40)
        for k, signs, positions in panel["failures"]:
            reads = f.bank() + extra(
                [
                    (a, b, d)
                    for (a, b, _), d in zip(
                        past(32, "net")["supports"][k], signs, strict=True
                    )
                ]
            )
            self.assertEqual(
                [
                    i
                    for i, row in enumerate(reads)
                    if sum(a * b for a, b in zip(row, q))
                ],
                positions,
            )
            self.assertLessEqual(len(positions), 4)

    def test_clique_cover(self):
        graph = {tuple(sorted(t)) for t in get("knots")["cycles"]["edges"]}
        panel = data("knots")
        blocks = panel["cliques"]
        self.assertEqual(sorted(sum(blocks, [])), sorted(set().union(*graph)))
        self.assertTrue(
            all(tuple(sorted(t)) in graph for g in blocks for t in combinations(g, 2))
        )
        self.assertTrue(
            all(
                tuple(sorted(t)) not in graph
                for t in combinations(panel["independent"], 2)
            )
        )
        self.assertEqual((len(blocks), len(panel["independent"])), (216, 175))

    def test_meta(self):
        r = data("meta")
        self.assertEqual(len(r["panels"]), 8)
        self.assertEqual(sum(r[1] for r in r["restored"]), 28008)
        self.assertEqual(sum(n for k, n in r["buckets"]), 3360)
        for arm, calls, legal, successes, shared, blocked in r["restored"]:
            self.assertEqual(legal, calls)
            self.assertEqual(blocked, 0)
        self.assertEqual(
            sum(u["skipped"] for u in data("search")["small"].values()), 19516
        )
        self.assertEqual(
            {
                k: v
                for a, k, v, _, _ in r["paid"]
                if a == "native" and k in ("normalized", "uniform", "path", "walsh")
            },
            dict(normalized=0, uniform=82, path=121, walsh=137),
        )

    def test_alphabet(self):
        rows = data("witness")
        self.assertEqual(len(rows), 407)
        for a, b, r in rows:
            self.assertEqual(r[0][1:], [0, 0])
            self.assertTrue(all(h[0] > g[0] and h[1] < g[1] for h, g in zip(r, r[1:])))
            for cap, bits, u, *q in r[1:]:
                self.assertEqual(len(q), u.bit_count() + 1)
                self.assertEqual(bits, u.bit_count() + max(map(int.bit_count, q)))

    def test_replays(self):
        for name in ["links", "pascal", "codes", "rival", "packing", "optics"]:
            self.assertEqual(render(run(name, {})), render(data(name)), name)

    def test_digits(self):
        from composition.thirtytwo.common import old
        from functools import reduce
        from operator import or_

        for panel, source in zip(data("digits"), old("digits"), strict=True):
            clauses = source["separate"][0]
            self.assertEqual(len(panel["rows"]), 400)
            for banks, relaxed, answers in panel["rows"]:
                for limit, cost, x, reads, installed in answers:
                    self.assertEqual(
                        cost, x.bit_count() + sum(i.bit_count() for i in installed)
                    )
                    self.assertLessEqual(
                        x.bit_count() + max(v.bit_count() for v in reads), limit
                    )
                    cover = [
                        reduce(or_, (v for e, v in zip(banks, installed) if j in e))
                        for j in range(6)
                    ]
                    if not relaxed:
                        self.assertTrue(all(not y & ~u for y, u in zip(reads, cover)))
                    for masks in [reads, cover]:
                        z = x | sum(q << (132 + 132 * i) for i, q in enumerate(masks))
                        self.assertTrue(all(t & z for t in clauses))
            self.assertEqual([panel["rows"][k][2][2][1] for k in (360, 361)], [86, 85])
            for i, j in [(0, 1), (2, 3)]:
                self.assertEqual(
                    *[[v[:2] for v in panel["fronts"][k][-1]] for k in (i, j)]
                )

    def test_library(self):
        from composition.thirtyfour.transport import library

        r = data("transport")
        y = library([past(32, "transport"), get("transport"), r["extension"]])
        for k in y:
            self.assertEqual(render(y[k]), render(r[k]))
        self.assertEqual(
            [v[:2] for v in r["joint"]["front"]],
            [[46, 291], [47, 289], [48, 284], [49, 269], [50, 268]],
        )
        for _, menu in r["menus"]:
            for n, bill, hist, planes in menu:
                mass = sorted(
                    sum(1 + i % 3 for i in range(h.bit_length()) if h >> i & 1)
                    for h, x, y in planes
                )
                self.assertEqual(mass, sorted(hist))
                paid = 0
                while len(mass) > 1:
                    paid += mass[0] + mass[1]
                    mass = sorted(mass[2:] + [sum(mass[:2])])
                self.assertEqual(bill, paid)

    def test_walsh_deadlines(self):
        for row, ref in zip(data("walsh"), past(32, "walsh"), strict=True):
            self.assertEqual(row["graphs"], ref["graphs"])
            self.assertEqual(row["slack"], ref["slack"])
            bits = 0
            for key, novel, prices in row["proofs"]:
                self.assertFalse(novel & bits)
                bits |= novel
            self.assertEqual(
                bits, sum(1 << (a + 12 * b + 144 * c) for a, b, c in row["dates"])
            )
            first = [q[0] for q in ref["rows"]]
            for x, y in [(first, row["dates"]), (row["dates"], first)]:
                for t in x:
                    self.assertTrue(any(all(i <= j for i, j in zip(u, t)) for u in y))

    def test_remaining_invariants(self):
        for k, row in data("union"):
            self.assertEqual(len(k), 2)
            self.assertEqual(sum(len(z[-1]) for z in row["records"] if z[3]), 294)
            self.assertFalse(
                any(proof for z in row["records"] if z[3] for order, proof in z[-1])
            )
        self.assertEqual(
            [t["window"][1:] for t in data("links")["result"]],
            [[240, 540, 288, 0, 240, 116]] * 2,
        )
        self.assertEqual(len(data("versions")), 32)
        self.assertTrue(all(a > b for *_, (a, b), rows in data("versions")))
        self.assertEqual(sum(sum(n for k, n in r[-2]) for r in data("suppliers")), 823)
        self.assertFalse(any(r[-1] for r in data("suppliers")))
        self.assertEqual(data("seventh")["coverage"]["open"], 5897170)
        self.assertEqual(data("smooth")["four"]["equal_changed"], 41)
        self.assertEqual(
            [sum(z[i][1] is None for v, z in data("ranks")) for i in range(3)],
            [15, 3, 15],
        )
        self.assertTrue(all(t["stopped"] and not t["proof"] for t in data("packets")))

"""Campaign XXI tests of the witnesses, necessary conditions and exact replays."""

import json
from collections import Counter
from itertools import product
from math import comb
from pathlib import Path
from unittest import TestCase

from composition.campaign20 import ARCHIVE as XX
from composition.campaign21 import ARCHIVE, PANELS, render
from composition.nineteen import transport
from composition.twentyone import (
    chiral,
    comparisons,
    compiler,
    fox,
    matrix,
    rdic,
    union,
    variations,
    walsh,
    wires,
)


def read(name, root=ARCHIVE):
    return json.loads((root / (name + ".json")).read_text())


class Panels(TestCase):
    def test_records(self):
        for k in PANELS:
            self.assertEqual(json.loads(render(read(k))), read(k))
            self.assertGreater(read(k + "-seconds")["total"], 0)

    def test_new_dots(self):
        dots = list(compiler.quadruples())
        self.assertEqual(len(dots), 3546)
        canonical = set()
        for d in dots:
            products = {tuple(x * y for x in u for y in v) for u, v in d}
            self.assertEqual(len(products), 4)
            self.assertEqual(list(map(sum, zip(*products))), [1, 0, 0, 0, 1, 0, 0, 0, 1])
            canonical.add(frozenset(products))
        self.assertEqual(len(canonical), len(dots))

    def test_compiler(self):
        d = read("compiler")
        self.assertEqual(d["counts"]["single"], 41 * 9 * 255 * d["four"])
        self.assertEqual(d["counts"]["double"], len(d["examples"]) * (d["bases"] + d["four"]) ** 2)
        self.assertFalse(d["wins"])
        r = d["program"]
        self.assertTrue(any(j >= d["bases"] for i, j in r["path"]))
        p = compiler.p
        for i, j in product(range(9), repeat=2):
            self.assertEqual(
                p.execute(r, p.a.UNIT[i], p.a.UNIT[j]),
                [int(i % 3 == j // 3 and i // 3 * 3 + j % 3 == k) for k in p.indices(r["mask"])],
            )

    def test_graphs(self):
        b = transport.b
        src = read("transport", b.TEN)
        opts = read("transport", b.ARCHIVE)
        counts = Counter()
        for k, r in read("transport").items():
            if not r["graphs"]:
                continue
            _, spaces, h = b.data(src[k])
            self.assertEqual(len({(tuple(g), m) for g, m, c in r["graphs"]}), 33147)
            self.assertEqual(r["sections"], sum(len(c) for g, m, c in r["graphs"]))
            replayed = set()
            for g, m, choices in r["graphs"]:
                count = sum(i in g and j in g for i, j in h)
                self.assertEqual(count - m.bit_count(), len(g) - 3)
                for code, *s in choices:
                    self.assertGreaterEqual(code, 0)
                    tag = len(g), code > 0
                    counts[tag] += 1
                    if tag not in replayed:
                        edges = {
                            (g.index(i), g.index(j)): h[i, j]
                            for l, (i, j) in enumerate(h)
                            if m >> l & 1
                        }
                        section = [opts[k]["options"][i][a] for i, a in zip(g, s, strict=True)]
                        v = b.glue(
                            [spaces[i] for i in g],
                            edges,
                            src[k]["reading"],
                            section,
                            code or 190000,
                        )
                        self.assertIsNotNone(v)
                        self.assertEqual(bool(v), bool(code))
                        replayed.add(tag)
        self.assertEqual(sum(counts.values()), 169148)

    def test_previous_survivors(self):
        pop = read("population", XX)
        old = read("matrix", XX)
        sizes = Counter()
        for k, data in read("matrix")["windows"].items():
            masks = {m for t, u in pop[k].items() if t.endswith("8") for m in u["sample"]}
            self.assertEqual(
                [r[0] for r in data], [m for m, x, *_ in old[k] if not x and m in masks]
            )
            for r in data:
                self.assertEqual(len(r), 46)
                self.assertEqual(r[40], 0)
                self.assertEqual(r[10], r[15])
                self.assertLessEqual(r[10], r[1])
                self.assertLessEqual(r[25], min(2, r[16]))
                sizes["windows"] += 1
                sizes["reject"] += r[10] > 0
                sizes["controls"] += r[31]
        self.assertEqual(sizes, dict(windows=2631, reject=74, controls=2857))

    def test_binary_lines(self):
        self.assertEqual(matrix.dense(), [(16, 8), (17, 8)])
        self.assertEqual(matrix.dimension([3, 5, 6, 9, 10, 12]), 3)

    def test_four_roots(self):
        r = read("walsh")
        a, b = walsh.replay(walsh.a.x.library())
        self.assertEqual([a["price"], b["price"]], [56, 56])
        self.assertEqual([list(z) for z in b["ops"]], r["example"]["ops"])
        self.assertEqual([x for x, n in r["scores"]], [24, 27])
        self.assertEqual(r["boundaries"], read("walsh", XX)["boundaries"])

    def test_all_rotations(self):
        r = read("rotations")["records"]
        self.assertEqual(len(r), 448)
        for (cert, a, b, c), old in zip(r, read("rotations", XX)["records"], strict=True):
            self.assertEqual(cert, old[1])
            self.assertEqual(c[0], a[0] + b[0])
            self.assertTrue(all(x >= 0 for x in a + b + c))
        self.assertEqual(sum(x[0] for x in r), 923365)

    def test_frozen_rules(self):
        r = read("execution")
        self.assertEqual(
            r["scores"], [sum(s["prices"][k - 1] for s in r["streams"]) for k in (6, 9)]
        )
        self.assertEqual(sum(r["delta"]), -1987)
        self.assertEqual(sum(d > 0 for d in r["delta"]), 10)
        previous = read("primes", XX)
        for v in read("primes"):
            before = next(x for x in previous if x["degree"] == v["degree"] and x["start"] == 1008)
            self.assertEqual(
                before["selected"]["union"]["constants"], v["selected"]["frozen"]["constants"]
            )
            self.assertLessEqual(max(x["hits"] for x in v["selected"].values()), v["oracle"])


class Arithmetic(TestCase):
    def test_concentration(self):
        r = read("digits")
        self.assertEqual(r["weighted"], read("digits", XX)["strict"])
        rows = r["classes"]
        self.assertEqual(sorted(x[0] for x in rows), list(range(428)))
        self.assertEqual(rows[0][1:3], [113, 1])
        for j in (3, 4):
            self.assertEqual(sum(x[j] for x in rows), 5 * sum(x[j + 2] for x in rows))
        for k, n, q in r["curve"]:
            self.assertEqual([n, q], [sum(x[j] for x in rows[:k]) for j in (5, 6)])

    def test_addressed_proofs(self):
        data = read("rdic")
        loops = next(r["loops"] for r in rdic.u.charts() if r["centre"] == data["centre"])
        obs = {b: rdic.u.observe(loops, b) for b in (*rdic.u.BASES, 48)}
        for r, n, old in zip(
            data["records"], (4, 44), read("rdic", XX)["records"][2]["counts"], strict=True
        ):
            self.assertEqual(r["cases"], old["alternate"])
            self.assertEqual(len(r["proofs"]), n)
            self.assertEqual(sum(k for t, k in r["types"]), r["cases"])
            for proof in r["proofs"]:
                rdic.verify(proof, obs)
                rows = [obs[b][i] for b, i in proof["rows"]]
                for j in range(len(rows)):
                    space = rdic.u.flags(rdic.u.reduce_flags(rows[:j] + rows[j + 1 :]))[
                        r["level"] - 1
                    ]
                    self.assertTrue(rdic.prev.outside(space, 20))

    def test_cubes(self):
        r = read("wires")
        for d, tag, number in ((2, "pair", 5), (3, "triple", 19)):
            rec = r[tag]
            self.assertEqual(len(rec["ideals"]), number)
            costs = {}
            for I, k, s, a, b in rec["ideals"]:
                self.assertEqual([a, b], list(map(sum, zip(*(rec["cells"][i] for i in I)))))
                self.assertEqual(s, (a + b - 1) // b)
                self.assertEqual(set(I), {i & j for i in I for j in range(1 << d)})
                if k:
                    self.assertLessEqual(s, 2)
                costs[tuple(I)] = s
            self.assertEqual(max(costs.values()), 3)
            self.assertEqual(
                wires.w.price([wires.partition(h) for h in rec["shapes"]], len(rec["params"])), 3
            )

    def test_all_profiles(self):
        r = read("wires")
        self.assertEqual(len(r["menu"]), 45)
        for t, h in r["menu"]:
            self.assertEqual(list(wires.w.profile(wires.partition(h))), t)
        for i, rec in enumerate(r["panels"]):
            n = 2 if i < 3 else 3
            self.assertEqual(
                sum(rec["counts"][k] for k in ("mixed", "same", "equal")), comb(44 + n, n)
            )
        self.assertEqual([p["counts"].get("equal_gap", 0) for p in r["panels"][:3]], [9, 8, 0])

    def test_fox_cover(self):
        data = read("fox")
        for name, path, sign in [
            ("intervals", "fox_path.txt", 1),
            ("opposite", "fox_opposite.txt", -1),
        ]:
            slabs = data[name]
            self.assertEqual([slabs[0][0], slabs[-1][1]], [0, fox.D])
            self.assertTrue(all(a[1] == b[0] for a, b in zip(slabs, slabs[1:])))
            for i, j, r, q, lo, g, k in slabs:
                self.assertTrue(i < j and r > 0 and q < 500000 and lo > 0 and g > 0)
            rows = [
                list(map(int, l.split()))
                for l in Path(fox.__file__).with_name(path).read_text().splitlines()
            ]
            segments = [(a, b) for a, b in zip(rows, rows[1:]) if len(a) > 25]
            self.assertEqual(len(segments), len(slabs))
            for i in {
                0,
                len(slabs) // 2,
                len(slabs) - 1,
                *[
                    j
                    for j in range(1, len(slabs))
                    if segments[j - 1][1][:25] != segments[j][0][:25]
                ],
            }:
                a, b = segments[i]
                self.assertEqual(fox.certify(a[:25], b[:25], a[25:], sign)[1:], slabs[i][2:])

    def test_original_symmetric_coefficients(self):
        t, base, a, b = fox.panel()
        y = [j * j - 10 for j in range(24)]
        value, jac = fox.forms(y, t)
        R = base + [a, b]
        v, J = fox.f.equations(y, t, R)
        self.assertEqual([fox.dot(r, value) for r in R], v)
        self.assertEqual([[fox.dot(r, col) for col in zip(*jac)] for r in R], J)
        self.assertEqual(fox.f.rank(R), 15)
        with self.assertRaises(ArithmeticError):
            fox.certify([0, *y], [1, *y])

    def test_outside_plane(self):
        # Independent endpoint check using the older rational Jacobian and
        # Gauss-Jordan implementation, perturbing every observed coefficient.
        t, base, a, b = fox.panel()
        grad = [[(i == k) * j + (j == k) * i for i, j in t] for k in range(1, 7)]
        self.assertEqual(fox.f.rank(base + grad), 15)
        self.assertEqual(fox.f.rank(base + [a, b] + grad), 15)
        panel = read("fox")
        self.assertEqual(panel["ranks"], [13, 15, 15, 15])
        for name, path, sign in [
            ("intervals", "fox_path.txt", 1),
            ("opposite", "fox_opposite.txt", -1),
        ]:
            slabs = panel[name]
            rows = [
                list(map(int, l.split()))
                for l in Path(fox.__file__).with_name(path).read_text().splitlines()
            ]
            segments = [(x, y) for x, y in zip(rows, rows[1:]) if len(x) > 25]
            i = max(range(len(slabs)), key=lambda i: slabs[i][-1])
            self.assertEqual(slabs[i][-1], 13 if sign == 1 else 14)
            l, h, r, _, _, _, k = slabs[i]
            x, y = segments[i]
            cols = x[25:]
            u = [a + b for a, b in zip(x[1:25], y[1:25])]
            mid = [a * (2 * fox.D - l - h) + sign * b * (l + h) for a, b in zip(a, b)]
            _, jac = fox.f.equations(u, t, base + [mid])
            _, inverse = fox.f.inverse(jac, cols)
            for row in (x, y):
                pos = row[0]
                scalar = [
                    2 * ((fox.D - pos) * a + sign * pos * b + fox.D * fox.f.Q((-1) ** i, 10**k))
                    for i, (a, b) in enumerate(zip(a, b))
                ]
                value, jac = fox.f.equations([2 * z for z in row[1:25]], t, base + [scalar])
                residual = max(abs(fox.dot(q, value)) for q in inverse)
                err = max(
                    sum(abs(fox.dot(q, [r[j] for r in jac]) - (j == cols[i])) for j in cols)
                    for i, q in enumerate(inverse)
                )
                self.assertLess(residual + r * err, r)


class Planning(TestCase):
    def test_jones_new_masks(self):
        r = read("variations")
        new = [*r["new"], *r["extra"], *r["nearby"]]
        self.assertEqual(len({f for f, *_ in new}), 68)
        self.assertEqual(r["masks"], [1347, 1411, 1412, 1415])
        for f, *q in new:
            self.assertEqual(f, variations.mask(q))
            self.assertEqual(f & 1048, 0)
            self.assertGreaterEqual(min(q), 0)
        self.assertEqual(
            [variations.mask(q) for q in variations.targeted()],
            [292, 292, 8484, 8484, 8228, 8231, 8292, 8295],
        )

    def test_independent_ceiling(self):
        from composition.nineteen.variations import boundary

        r = read("variations")
        masks = {f for f in range(1 << 14) if not f & 1048 and f & 4128 == 4128}
        masks.update(dict(boundary()))
        masks.update(f for f, *_ in read("variations", XX)["new"])
        masks.update(f for key in ("new", "extra", "nearby") for f, *q in r[key])
        self.assertEqual(len(masks), 1415)
        g, roots, _ = variations.j.p.graph()
        _, work, _ = variations.j.t.compile_batch(g, roots, [])
        groups = variations.j.grouped(work)
        # Reconstruct the five surviving coordinate equalities without modular elimination.
        coords = {}
        for f in masks:
            for u in groups:
                if u & 1048:
                    continue
                t = f | u
                if t == u:
                    continue
                for c, x in variations.vector(f, {u: 1}).items():
                    coords.setdefault(c, set()).add((f, u, x))
        self.assertEqual(len(coords), 7270)
        self.assertEqual(len({frozenset(v) for v in coords.values()}), 7265)
        for tag in ("width", "calibrated"):
            d = r["diagnostics"][tag]
            self.assertFalse(d[-1]["defects"])
            self.assertEqual(d[-1]["rank"], r["upper"][-1])
            self.assertEqual(d[-1]["rank"] + 89088, 96353)
            self.assertEqual({(f, u) for f, u, z in d[-2]["defects"]}, {(8292, 128), (8292, 512)})
            for (a, x), (b, y) in d[-1]["kernel"]:
                self.assertEqual(coords[a], coords[b])
                self.assertEqual(x + y, 1000000007)

    def test_cutoff(self):
        self.assertEqual(comparisons.choose({}), ("fold", 1))
        entries = {16 * (1 << i) + i: 1 for i in range(9)}
        self.assertEqual(comparisons.choose(entries), ("full", 257))
        self.assertEqual(comparisons.choose(entries, 512), ("fold", 512))
        self.assertEqual(Counter(x["choice"] for x in read("comparisons")), {"full": 22, "fold": 4})
        for d in read("comparisons"):
            self.assertEqual(d["lookahead"], min(257, d["states"]))
            self.assertEqual(sorted(d["order"]), list(range(14)))
            self.assertGreater(d["ties"], 0)

    def test_joint_minimality(self):
        # Exhaust the future insertion relation itself, with two distinct observers.
        tables = [[int(m & 7 == 7) for m in range(256)], [int(bool(m & 14)) for m in range(256)]]
        a, b = union.joint(tables)
        truth = [tuple(v[m | x] for v in tables for x in range(16)) for m in range(256)]
        self.assertEqual(len(set(a)), len(set(truth)))
        self.assertEqual(len(set(zip(a, truth))), len(set(a)))
        self.assertEqual(b, [m & 15 for m in range(256)])

    def test_future_union(self):
        r = read("union")
        totals = list(map(sum, zip(*r["records"])))
        self.assertEqual(totals[3:], [3951, 4102, 5336, 9618, 11474, 12462, 17428, 24050])
        for _, c, k, *row in r["records"]:
            self.assertEqual(row[:4], sorted(row[:4]))
            self.assertEqual(row[4:], sorted(row[4:]))
            self.assertTrue(all(x <= y for x, y in zip(row[:4], row[4:])))

    def test_probes(self):
        records = read("chiral")["records"]
        for k, m in enumerate(range(3, 9)):
            binary, five, linear = records[3 * k : 3 * k + 3]
            for r in binary, five:
                self.assertEqual(r["states"], r["visible"])
            self.assertEqual(binary["adaptive"][0], m - 2)
            self.assertEqual(five["adaptive"][0], m - 3)
            if m >= 4:
                self.assertEqual(five["fixed"][0], m - 1)
                self.assertEqual(linear["adaptive"][0], m)
            if m >= 5:
                self.assertEqual(binary["fixed"][0], m)
            self.assertLess(linear["visible"], linear["states"])

    def test_adaptive_adversary(self):
        for n in range(4, 17):
            all_bits = (1 << n) - 1
            w = [2**i for i in range(n)]
            v = chiral.read(w, (all_bits, 0, 2))
            for i in set(range(n)) - {1, 2}:
                self.assertEqual(v, chiral.read(w, (all_bits ^ (1 << i), 1, 2)))
            w = list(range(1, n + 1))
            v = chiral.read(w, (all_bits, 0, 3))
            for i in range(n):
                j = int(i in (0, 2))
                self.assertEqual(v, chiral.read(w, (all_bits ^ (1 << i), j, j + 2)))

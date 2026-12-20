"""Independent arithmetic checks for the six XXVI extensions."""

from collections import Counter
from itertools import combinations
from math import comb, factorial, prod
from pathlib import Path
from unittest import TestCase

from composition.campaign26 import ARCHIVE
from composition.twentysix.common import get
from composition.twentysix import fox, phase, recovery
from test_composition25_math import det


def panel(key):
    return get(key, ARCHIVE)


class Arithmetic(TestCase):
    def test_wire_polynomials(self):
        p = panel("wires")
        q = p["search"]
        self.assertEqual(p["prior"], [2020, 81769, 31657, 0])
        self.assertEqual([r[-1] for r in q["records"]], [0] * 10 + [568, 2223])
        self.assertEqual(sum(r[1] for r in q["records"]), comb(44, 11))
        hist = Counter()
        for hit, row in zip(q["hits"], p["replay"]["rows"], strict=True):
            n, *mult = hit[:8]
            terms = [[1, r - 1, c - r] for c, r in (q["types"][j] for j in hit[8:])]
            e = []

            def extend(p, v):
                return [
                    sum(a * b for a, b in zip(v, reversed(p[max(0, j - 2) : j + 1])))
                    for j in range(len(p))
                ]

            t = [1] + [0] * 2 * n
            for v in terms:
                t = extend(t, v)
            for k in reversed(range(8)):
                e.append(sum(t) - 2 * sum(t[: n - k + 1]))
                if k:
                    t = extend(t, [1, 16, 1])
            e.reverse()
            self.assertTrue(all(v < 0 for v in e[2:]))
            self.assertEqual(row[0], e[0] + sum(mult) * e[1])
            bounds = []
            for k in mult:
                delta = sum(mult) - k
                bounds.extend(
                    [
                        e[0] + e[1] * delta,
                        e[0] + k * e[1] + delta * max(0, e[1] + k * e[2]),
                    ]
                )
            self.assertEqual(max(bounds), row[1])
            self.assertLessEqual(row[1], 0)
            self.assertGreaterEqual(row[0], row[3])
            self.assertGreater(row[3], 0)
            hist.update(dict(enumerate(row[2], 8)))
        self.assertEqual(sum(hist.values()), 625659)
        self.assertEqual([[k, hist[k]] for k in sorted(hist)], p["counts"])
        self.assertEqual(p["replay"]["rows"][0][0], 1003378917096108)

    def test_wire_unions(self):
        p = panel("wires")
        for q in p["replay"]["detailed"]:
            e = [a - 2 * b for a, b in q["cells"]]
            self.assertEqual(q["flow"]["price"], 3)
            self.assertEqual(q["flow"]["box"], 2)
            hist, least, top = p["replay"]["rows"][q["index"]][2:]
            live = {j for j in range(128) if any(i & j == j for i in top)}
            self.assertEqual(len(live), len(hist) + 7)
            self.assertGreaterEqual(sum(e[j] for j in live), least)
            # Direct union against independent intersections.
            total = 0
            for k in range(1, len(top) + 1):
                for part in combinations(top, k):
                    total += (-1) ** (k + 1) * sum(
                        d for j, d in enumerate(e) if all(i & j == j for i in part)
                    )
            self.assertEqual(total, sum(e[j] for j in live))

    def test_early_map_inverses(self):
        p = panel("recovery")
        axes = recovery.old.ROWS
        for program in p["menus"]:
            b = program["b"]
            y = program["Y"]
            for mask, bank in program["X"]:
                self.assertEqual(mask, sum(1 << j for j, q in bank))
                for label, row in bank:
                    for wire, u, c in row:
                        self.assertLessEqual(sum(t != 0 for t in p["letters"][u]), b)
                    for target, _ in bank:
                        v = p["letters"][target]
                        value = 0
                        for wire, u, c in row:
                            if wire in y[target]:
                                value += c * prod(
                                    comb(x, i)
                                    for d, a, r in zip(axes, v, p["letters"][u])
                                    for x, i in zip(d[a], d[r])
                                )
                        self.assertEqual(value, int(label == target))

    def test_delayed_prices(self):
        p = panel("recovery")
        self.assertEqual(len(p["cases"]), 63)
        self.assertEqual(
            p["prices"],
            [[[0, 0], 46], [[6, 0], 4], [[6, 1], 4], [[30, 2], 5], [[36, 3], 4]],
        )
        self.assertEqual(p["fused_72"], 15552)
        self.assertEqual(sum(c["common"][0][0] == 66 for c in p["cases"]), 12)
        top = []
        for c in p["cases"]:
            positive, negative = [c["mask"] & m for m in (51, 12)]
            self.assertEqual(c["branches"], [i for i in (positive, negative) if i])
            self.assertEqual(c["fixed_X"], c["common"])
            self.assertEqual(c["fixed_Y"], c["fixed_Z"])
            self.assertEqual([c["fixed_Z"], c["fixed_YZ"]], c["informed"])
            if any(row[-1] for row in c["lower"]):
                top.append(c["mask"])
            for part, s, n, choices in c["lower"]:
                self.assertEqual(bool(choices), n == 36 and s == 6)
                if choices:
                    self.assertEqual(choices, [1, 2, 3, 4])
        self.assertEqual(top, [10, 11, 14, 15, 26, 27, 30, 31])

    def test_marked_clock(self):
        p = panel("clocks")
        self.assertEqual(p["minimum"], 3)
        self.assertEqual(p["legacy"], [7, 21])
        self.assertEqual(len(p["robust"]), 15)
        self.assertEqual([r["prices"] for r in p["erasure"]], [[6, 11], [6, 12]])
        for key, wins in [
            ("unit", 20),
            ("additive", 280),
            ("independent_unit", 0),
            ("independent_multiplicative", 260),
        ]:
            q = p[key]
            self.assertEqual(len(q["successful"]), wins)
            for gap, ids, (lo, hi) in q["successful"]:
                v = det([[x for x, y in q["rows"][j]] for j in ids])
                self.assertLessEqual(lo, v)
                self.assertLessEqual(v, hi)
                self.assertGreater(gap, 0)
        obs = get("clocks")["observations"]
        for r in p["erasure"]:
            single = [
                [u[0] for u in a]
                + [(1 + b) * p["scale"]]
                + [a[j][0] + p["scale"] * b for j in r["indices"]]
                for a, b in zip(obs, [1, 1, 0, 0, 1, 1])
            ]
            pairs = [
                [a * b for a, b in zip(v, w)]
                for i, v in enumerate(single)
                for w in single[i:]
            ]
            for pivots, cols in zip(r["pivots"], (single, pairs)):
                # Evaluate reciprocals as exact rationals at the lower endpoints.
                mat = []
                for x, y, q in pivots:
                    nums = [cols[j][x] for i, j, h in pivots]
                    mat.append([prod(nums) // a for a in nums])
                self.assertNotEqual(det(mat), 0)

    def test_fox_monomials(self):
        p = panel("fox")
        self.assertEqual(p["extra"], [3, 5])
        self.assertEqual([len(s) for s in p["supports"]], [13, 11, 7])
        self.assertEqual(p["leaves"], 94)
        q = get("fox")
        h, k = [v["plane"] for v in q["planes"][:2]]
        self.assertEqual({w["index"] for w in p["collisions"]}, set(range(21)) - {13})
        for item in p["collisions"]:
            self.assertGreater(item["lower"], 0)
            if "legacy" in item:
                continue
            u = item["centre"]
            t = item["shift"]
            a, b = fox.old.mv(u, h), fox.old.mv(u[9:], k)
            v = [x * fox.A + t * y for x, y in zip(u[3:9], b)]
            z = [x * fox.A + t * y for x, y in zip(u[12:], a)]
            self.assertGreaterEqual(min(a + b + v + z), item["lower"])
            vals, _ = fox.x.forms(a + v + b + z, fox.MONOMIALS)
            self.assertGreaterEqual(abs(vals[13]), item["gap"])
            F, J = fox.old.value(fox.equations(h, k, item["index"]), u)
            self.assertEqual(
                [fox.x.dot(row, vals) for row in fox.BASE] + [vals[item["index"]]],
                [fox.A * r for r in F],
            )
            self.assertNotEqual(det([[r[i] for i in item["free"]] for r in J]), 0)

    def test_fox_first_nonzero(self):
        edges = panel("fox")["first_zero"]
        self.assertEqual(edges["first_nonzero_cost"], [[1, 1], [1, 0]])
        self.assertGreater(min(map(min, edges["coefficients"])), 0)
        q = get("fox")
        h, k = [v["plane"] for v in q["planes"][:2]]
        for j, r in enumerate(edges["witnesses"]):
            t = r["centre"]
            a, b = fox.old.mv(t, h), fox.old.mv(t[9:], k)
            v = [x * fox.A + r["shift"] * y for x, y in zip(t[3:9], b)]
            z = [x * fox.A + r["shift"] * y for x, y in zip(t[12:], a)]
            marked = a + b
            self.assertLessEqual(abs(marked.pop(6 * int(j != 0))), r["err"])
            self.assertGreaterEqual(min(marked + v + z), r["lower"])
            d = fox.x.forms(a + v + b + z, fox.MONOMIALS)[0]
            self.assertGreaterEqual(abs(d[13]), r["gap"])
        rays = q["cones"]["rays"]
        u = fox.old.mv([1, 4], rays[0][:2])
        w = fox.old.mv([3, 2], rays[1][:2])
        weights = list(
            map(int, (fox.HERE / "fox_edges.txt").read_text().splitlines()[-1].split())
        )
        self.assertGreater(fox.x.dot(weights, fox.old.minors(u, w)), 0)

    def test_fox_signed_cones(self):
        # Descend the left side in each dyadic fan. Use all complementary
        # minors of an interior sample, with a different removed row.
        p = panel("fox")
        q = get("fox")
        columns = list(combinations(range(14), 3))
        lines = (
            (Path(fox.__file__).parent / "fox_data.txt").read_text().splitlines()[19:]
        )
        for row, cert in zip(lines, p["regions"], strict=True):
            rays = []
            for i, ids in enumerate(cert["root"]):
                triangles = [q["cones"]["rays"][i][j] for j in ids]
                rays.append(
                    [[x * ((1 << 224) // sum(v)) for x in v] for v in triangles]
                )
            it = iter(map(int, row.split()))
            n = next(it)
            while n == -1:
                h, i, j = [next(it) for _ in range(3)]
                before = rays[h][:]
                for b in range(3):
                    rays[h][b] = [
                        a + c for a, c in zip(before[b], before[j if b == i else b])
                    ]
                n = next(it)
            u, w = [[sum(c) for c in zip(*v)] for v in rays]
            m = []
            for v in [u, w]:
                for i, r in enumerate(fox.old.f.image(v)):
                    m.append(r + [v[4] if i == 2 else v[2] if i == 4 else 0])
            self.assertGreater(u[5], 0)
            total = 0
            for _ in range(n):
                ids, c = columns[next(it)], next(it)
                matrix = [[x for j, x in enumerate(r) if j not in ids] for r in m[:-1]]
                total += c * (-1) ** sum(ids) * det(matrix)
            self.assertGreater(total, 0)
            self.assertGreater(cert["least"], 0)

    def test_walsh_literal(self):
        p = panel("walsh")
        self.assertEqual([q["core"] for q in p["examples"]], [62, 59, 67])
        self.assertEqual(p["sets"], [348332, 5428872113, 12585572, 1551626])
        self.assertEqual(p["signed"], [[0, 122026, 203551, 0], [1, 116960, 164720, 0]])
        self.assertEqual(sum(r[1] for r in p["signed"]), p["join"][-2])
        self.assertEqual(len(p["legacy"]["charges"]), 2)
        for prog in p["examples"]:
            self.assertEqual(len(prog["ops"]), prog["core"] + 16)
            for bit in range(16):
                v = [0] + [2 * int(i == bit) for i in range(16)]

                def read(t):
                    return (-1 if t < 0 else 1) * v[abs(t)]

                for i, j, e in prog["ops"]:
                    r = read(i) + read(j)
                    a = 1 << max(0, -e)
                    self.assertEqual(r % a, 0)
                    v.append((r // a) << max(e, 0))
                self.assertEqual(
                    [read(t) for t in prog["outputs"]],
                    [2 * (-1) ** (j & bit).bit_count() for j in range(16)],
                )

    def test_continuous_regret(self):
        p = panel("phase")
        self.assertEqual(p["conflicts"]["jones"], [315, 331, 282, 287, 187, 5097, 7740])
        self.assertEqual(p["conflicts"]["walsh"], [536576, 815872])
        families = p["jones"]["families"]
        self.assertEqual(
            [q["programs"][0]["peak"][1] for q in families[7:14]],
            [53811, 53811, 54997, 46863, 31056, 57321, 57321],
        )
        self.assertEqual(families[10]["count"], factorial(9) + 2 * factorial(8))
        for r in families:
            for z in r["programs"]:
                self.assertTrue(
                    all(b["margin"] is None or b["margin"] > 0 for b in z["bounds"])
                )
        for key, pair in p["walsh"].items():
            self.assertEqual(sum(len(g["pairs"]) for g in pair["per_group"]), 56)
            q = [r["optimum"] for r in pair["pooled"]["results"]]
            self.assertEqual(q[2]["polynomial"], [0, 0, 0, 0])
            self.assertEqual(q[2]["ties"], [5])
            self.assertEqual(q[1]["ties"], [0, 3] if key == "legacy" else [10, 11])

    def test_tail_prices(self):
        p = panel("phase")["tail"]
        self.assertEqual(p["counts"], p["verified"])
        self.assertEqual(p["orders"], 7247894)
        self.assertEqual(
            p["orders"], sum(n * factorial(14 - d) for d, n in enumerate(p["counts"]))
        )
        self.assertGreater(min(p["gap"][1:]), p["band"])
        self.assertEqual(p["frontier"], [[11341, 21673], [12753, 10250], [13825, 4994]])
        # Independent direct reprice of the specified extremal prefix at
        # t=1024 and at the limiting point.
        q = get("phase")
        clocks = phase.extend(get("clocks"))
        cases, windows = phase.scenarios(
            get("phase", phase.XXIV)["jones"], q["jones"], clocks
        )
        for d, *path in p["examples"]:
            order = path + sorted(set(range(14)) - set(path))
            values = [phase.old.direct(t, order)[0] for t in windows]
            self.assertIn(values, p["frontier"])
            self.assertEqual(max(values[0] - 11341, values[1] - 4994) * 9, p["optimum"])
            for r in phase.alternatives(cases, order, windows):
                for t in (6, 7):
                    c = phase.old.bounds(phase.reduce(r, t), clocks)
                    self.assertLessEqual(c[1], 22356 * clocks["scale"])

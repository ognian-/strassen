"""Direct controls on the XXIII arithmetic witnesses."""

import json
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
from math import comb
from pathlib import Path
from unittest import TestCase

from composition.campaign23 import ARCHIVE
from composition.twentythree import clocks, fox, phase, walsh, wires
from composition.twentythree import recovery as r


def get(key):
    return json.loads((ARCHIVE / (key + ".json")).read_text())


class Arithmetic(TestCase):
    def test_full_lattice(self):
        w = get("wires")
        search = w["search"]
        self.assertEqual([a[4] for a in search["records"]], [0] * 10 + [32, 146])
        for n, b, *_ in search["records"]:
            self.assertEqual(b, comb(n + 28, n - 4))
        for win in [w["control"], *search["winner"]]:
            n = len(win["params"])
            parts = [wires.x.partition(p) for p in win["shapes"]]
            self.assertEqual(wires.x.w.price(parts, n), 3)
            self.assertEqual(len(win["ideals"]), 19 if win is w["control"] else 167)
            for ideal, k, s, d, c in win["ideals"]:
                self.assertEqual(
                    [d, c], [sum(win["cells"][j][i] for j in ideal) for i in [0, 1]]
                )
                if k:
                    self.assertLessEqual(s, 2)
                self.assertEqual(s, (d + c - 1) // c)
        self.assertEqual(
            [e[0] for e in search["winner"][0]["ideals"] if e[2] > 2], [[0, 1, 2, 4, 8]]
        )

    def test_five_mixed(self):
        w = get("wires")
        self.assertEqual(len(w["mixed"]), 4282)
        self.assertEqual(
            [sum(q[i] for q in w["mixed"]) for i in [1, 2]], [106868, 17259]
        )
        self.assertFalse(any(q[3] for q in w["mixed"]))
        # Reconstruct the 7,580 nonempty five-dimensional ideals by sections.
        small = [()] + [q[0] for q in w["search"]["winner"][0]["ideals"]]
        ideals = [
            tuple(a) + tuple(j | 16 for j in b)
            for a, b in product(small, repeat=2)
            if a and set(b) <= set(a)
        ]
        self.assertEqual(len(ideals), 7580)
        free = [[18, 17, 1], [29, 24, 2], [30, 24, 1], [29, 24, 1], [30, 24, 2]]
        bg = w["search"]["winner"][0]["params"][:9]
        cells = []
        for mask in range(32):
            q = [1]
            for i, (c, t, k) in enumerate(free + bg):
                q = r.w.convolution(
                    q, [0, k, 0] if mask >> i & 1 else [1, t - 1, c - t]
                )
            cells.append(q)
        factored = [
            a
            for a in ideals
            if any(
                all(j | bit in a for j in a) or not any(j & bit for j in a)
                for bit in (1, 2, 4, 8, 16)
            )
        ]
        demand = list(map(sum, cells))
        for budget in (13, 14, 15):
            caps = [sum(q[: budget + 1]) for q in cells]

            def price(a):
                return Fraction(sum(demand[j] for j in a), sum(caps[j] for j in a))

            self.assertEqual(max(map(price, ideals)), max(map(price, factored)))

    def test_grafts(self):
        for panel in get("recovery")["panels"]:
            shape = panel["shape"]
            self.assertEqual(
                [d["separate"]["wire"] for d in panel["records"]],
                [6 * shape[2], 4, 2, 1],
            )
            points = r.keys(shape)
            self.assertEqual(
                sum(m for _, m in panel["types"]),
                len(panel["parts"][0])
                * len(panel["parts"][1])
                * len(panel["parts"][2]),
            )
            for addr in panel["parts"]:
                self.assertEqual(len({tuple(z) for group in addr for z in group}), 36)
            for d in panel["records"]:
                self.assertEqual(
                    d["cap"], sum(sum(x != 0 for x in pt) <= d["b"] for pt in points)
                )
                if d["fused"]:
                    self.assertEqual(d["fused"]["wire"], 2)
                for job in filter(None, [d["separate"], d["fused"]]):
                    self.assertEqual(job["transport"][0], 216**3)
                    used = Counter()
                    for ell, h, y, idx in job["slots"]:
                        labels, rows, inverse = job["bank"][idx]
                        used.update((k, y) for k in labels)
                        if h not in [0, 5, 85, 215]:
                            continue
                        for k, output in zip(labels, inverse):
                            for j in labels:
                                total = 0
                                for i, coeff in output:
                                    degree = sum(
                                        (sum(r.TRI[u]) + v + 5) // 6
                                        for u, v in zip(points[i], r.H[h])
                                    )
                                    target = d["b"] + sum(bool(v) for v in r.H[y])
                                    self.assertLessEqual(degree, target)
                                    total += (
                                        coeff
                                        * 7 ** (target - degree)
                                        * 7**degree
                                        * self.evaluation(points[i], points[j])
                                    )
                                self.assertEqual(total, 7**target * int(j == k))
                    self.assertEqual(set(used.values()), {1})
                    self.assertEqual(len(used), 216 * len(points))

    @staticmethod
    def evaluation(x, y):
        a = 1
        for i, j in zip(x, y):
            for m, n in zip(r.TRI[i], r.TRI[j]):
                a *= comb(n, m)
        return a

    def test_pencils(self):
        p = get("fox")["projective"]
        self.assertEqual(len(p["good"]), 276)
        self.assertEqual(p["tests"], 3039312)
        self.assertTrue(all(len(r[-1]) >= 7 for r in p["good"]))
        self.assertEqual(Counter(k[-1] for k in p["drops"]), {11: 321})
        # Verify every exception by constructing observation columns independently.
        ts, base, *_ = fox.x.panel()

        def columns(i, j, p0):
            a, b = p["vectors"][2 * i : 2 * i + 2]
            vec = b if j == p0 else [t + j * s for t, s in zip(a, b)]
            for e in r.w.identity(6):
                terms = [
                    vec[i - 1] * e[j - 1] + int(i != j) * vec[j - 1] * e[i - 1]
                    for i, j in ts
                ]
                yield [sum(x * y for x, y in zip(row, terms)) for row in base]

        for prime, i, j, u, v, k, rank in p["drops"]:
            self.assertEqual(
                fox.f.rank([*columns(i, u, prime), *columns(j, v, prime)]), rank
            )
        self.assertEqual(get("fox")["seven"]["by_degree"], [50, 125, 252])

    def test_tube(self):
        c = get("fox")["tube"]
        count = 0
        for sign, name in enumerate(["fox_path.txt", "fox_opposite.txt"]):
            chain = c["chains"][sign]
            data = [
                list(map(int, t.split()))
                for t in Path(fox.x.__file__).with_name(name).read_text().splitlines()
            ]
            steps = [(p, q) for p, q in zip(data, data[1:]) if len(p) > 25]
            tail = 0
            for i, j, a, b, rad, lo, gap, tries in chain["intervals"]:
                self.assertEqual(tail, i)
                self.assertGreater(min(lo, gap, tries, rad), 0)
                self.assertGreater(min(3000 * a, 1800 * b), c["scale"])
                count += 1
                tail = j
            self.assertEqual(tail, 65536)
            for j in (2, 3):
                i = min(range(len(steps)), key=lambda i: chain["intervals"][i][j])
                self.assertEqual(
                    fox.certify(*steps[i], chain["sign"], c["third"]),
                    chain["intervals"][i],
                )
        self.assertEqual(count, 5092)

    def test_sample_recovery(self):
        record = get("clocks")
        s = record["scale"]
        bg, cells, ideals = clocks.data()
        for state, m in enumerate(record["models"]):
            self.assertEqual(m["places"], [7, 12][state])
            self.assertTrue(
                all(
                    v[2][0] > m["trial"][m["pick"]][2][1]
                    for i, v in enumerate(m["trial"])
                    if i != m["pick"]
                )
            )
            for i, row in enumerate(m["T"]):
                for j, col in enumerate(zip(*m["K"])):
                    terms = [[x * y for x in a for y in b] for a, b in zip(row, col)]
                    goal = s**2 * int(i >= j)
                    self.assertLessEqual(sum(map(min, terms)), goal)
                    self.assertGreaterEqual(sum(map(max, terms)), goal)
            alt = [x + y for x, y in zip(cells[0], m["alternative"][3])]
            self.assertGreaterEqual(min(alt), 0)
            self.assertEqual(sum(alt), sum(cells[0]))
            self.assertEqual(clocks.decide(bg, [alt] + cells[1:], ideals)["price"], 2)
            self.assertEqual(record["base"]["price"], 3)
            err = s // [500, 500000][state]
            self.assertLess(m["noise"][m["closest"]][1], err)
            seen = [v[0] for v in m["replay"]]
            for k, q in zip(seen[0], seen[-1]):
                self.assertLessEqual(max(abs(x - y) for x in k for y in q), 2 * err)
            for a, h in zip(cells + [alt], m["replay"]):
                self.assertEqual(h[1], [sum(a[: j + 1]) for j in range(7)])

    def test_jones(self):
        data = get("phase")
        self.assertEqual(
            [[p["disjoint"], p["errors"]] for p in data["jones"].values()],
            [[225, 225]] * 3 + [[216, 216]],
        )
        q, v = phase.c.population(23023, 16)
        raw = phase.c.batch(q + v)
        for key, panel in data["jones"].items():
            flags, work, z = phase.c.intervene(raw, *map(int, key.split("/")))
            i, j, base, corners, *_ = panel["cases"][0]
            for (s, t), fix, (cost, ties, idx) in zip(phase.old.SIGNS, base, corners):
                w = phase.weight(i, j, s, t)
                weighted = (
                    flags,
                    work,
                    [[w[k % 16] * x for x in row] for k, row in enumerate(z)],
                )
                self.assertEqual(phase.c.direct(weighted, panel["orders"][0][0]), fix)
                self.assertEqual(
                    phase.c.direct(weighted, panel["orders"][idx][0]), cost
                )
            ref, order, n = phase.p.j.exact(14, phase.p.prices_from_groups(weighted))
            self.assertEqual(
                [cost, ties, panel["orders"][idx][0]], [ref, n, list(order)]
            )

    def test_signed_programs(self):
        a = get("phase")
        self.assertEqual([a["walsh"][k] for k in ("disjoint", "errors")], [176, 120])
        self.assertEqual(a["uniform"]["disjoint"], 0)
        for d in [a["walsh"], a["uniform"], *a["jones"].values()]:
            self.assertEqual(d["traces"], [[16, 2, 4, 2]] * 2)
            for i, j, base, rows, target, value, gap, joint in d["cases"]:
                stream = [r[0] for r in rows]
                self.assertEqual(sum(base), d["base"] * 16)
                self.assertEqual(base[0] + base[3] - base[1] - base[2], 4 * target)
                self.assertEqual(stream[0] + stream[3] - stream[1] - stream[2], value)
                self.assertEqual(gap, sum(base) - sum(stream))
                self.assertEqual(not joint, gap > 0)

    def test_walsh_witnesses(self):
        d = get("walsh")
        self.assertEqual(d["minimum"]["core"], 56)
        self.assertTrue(all(x < y for name, n, x, y in d["bounds"]))
        self.assertEqual(
            [r[0] for r in d["scores"]], [26, 99, 24, 26, 99, 99, 25, 24, 99]
        )
        for record in [*d["examples"].values(), d["minimum"]]:
            for j in range(16):
                row = [Fraction(0)] + [Fraction(int(i == j)) for i in range(16)]

                def read(t):
                    return row[abs(t)] * (1 if t > 0 else -1)

                for a, b, k in record["ops"]:
                    row.append(read(a) * Fraction(2) ** k if k else read(a) + read(b))
                self.assertEqual(
                    [read(t) for t in record["outputs"]],
                    [phase.sign(i, j) for i in range(16)],
                )

    def test_coupled_omissions(self):
        # Use the unpacked eight-coordinate vectors for the projected 24.
        score, *_, (arm, tail, need, omit) = get("walsh")["scores"][7]
        lib = walsh.x.library()
        names = sorted({w for b in lib for w in b.address})
        dep = lib[arm].deps
        raw = {tuple(s * x for x in v): k for v, k in dep.items() for s in (-1, 1)}
        fixed = 0
        for i in need:
            if i not in omit:
                fixed |= dep[names[i]]

        def delta(u, v):
            return tuple(x - y for x, y in zip(u, v))

        def pair(u):
            return {d | raw[delta(u, t)] for t, d in raw.items() if delta(u, t) in raw}

        def possible():
            for a, b, c in permutations(omit):
                for h, d in raw.items():
                    common = delta(names[a], h)
                    for sign in (-1, 1):
                        correction = delta(common, tuple(sign * z for z in names[b]))
                        if correction in raw:
                            for q, w in product(pair(common), pair(names[c])):
                                live = fixed | raw[correction] | d | q | w
                                if all(
                                    names[k] not in dep or dep[names[k]] | live != live
                                    for k in omit
                                ):
                                    yield tail + live.bit_count()

        self.assertEqual(min(possible()), score)

    def test_clock_switch(self):
        moving = get("phase")["walsh"]
        data = get("clocks")
        clock = data["models"][0]
        unit = data["scale"]

        # Histograms use one row per degree, measured on the same impulse stream.
        def coeff(i, j, x, y, row):
            poly = [0] * 7
            for a, (count, k) in enumerate(zip(row, phase.weight(i, j, x, y))):
                poly[a.bit_count()] += count * k
            return poly

        def observe(poly, weights):
            return [sum(c * z[t] for c, z in zip(poly, weights)) for t in (0, 1)]

        count = 0
        classes = Counter()
        for i, j, costs, opts, direct, switched, gap, ties in moving["cases"]:
            if gap == 0 or switched != 4 * direct:
                continue
            count += 1
            classes[i & 9, j & 9] += 1
            readings = []
            target = []
            for x, y in phase.old.SIGNS:
                candidates = [coeff(i, j, x, y, p[2]) for p in moving["programs"]]
                target.append(candidates[0])
                prices = []
                for q in clock["K"]:
                    values = [observe(poly, q) for poly in candidates]
                    prices.append([min(v[side] for v in values) for side in (0, 1)])
                readings.append(prices)
            goal = [
                sum(x * y * z for (x, y), z in zip(phase.old.SIGNS, term)) // 4
                for term in zip(*target)
            ]
            assert sum(goal) == direct
            signed = [
                [
                    (
                        sum(
                            x * y * t[h ^ (x != y)]
                            for (x, y), t in zip(phase.old.SIGNS, term)
                        )
                    )
                    for h in (0, 1)
                ]
                for term in zip(*readings)
            ]
            mistakes = 0
            for k, row in enumerate(clock["K"]):
                actual = sum(g * z[0 if g >= 0 else 1] for g, z in zip(goal, row))
                upper = sum(g * z[1 if g >= 0 else 0] for g, z in zip(goal, row))
                if 4 * actual > signed[k][1] or 4 * upper < signed[k][0]:
                    mistakes += 1
            self.assertEqual(mistakes, 6)
            changed = []
            for k, row in enumerate(clock["T"]):
                terms = [
                    [a * b for a in weight for b in reading]
                    for weight, reading in zip(row, signed)
                ]
                lo = sum(map(min, terms))
                hi = sum(map(max, terms))
                mid = 4 * sum(goal[: k + 1]) * unit**2
                if lo > mid + 2 * unit**2 or hi < mid - 2 * unit**2:
                    changed.append(k)
                else:
                    assert mid - 2 * unit**2 < lo <= hi < mid + 2 * unit**2
            self.assertEqual(changed, list(range(6)))

        self.assertEqual(count, 56)
        self.assertEqual(classes, {(1, 9): 16, (9, 1): 16, (0, 8): 12, (8, 0): 12})

    def test_every_clock(self):
        m = get("phase")["walsh"]
        rows_by_program = [p[2] for p in m["programs"]]
        self.assertEqual(rows_by_program[0], rows_by_program[3])
        self.assertEqual(rows_by_program[1], rows_by_program[2])
        self.assertEqual(
            [
                q
                for q, values in enumerate(zip(*rows_by_program))
                if len(set(values)) > 1
            ],
            [0, 1, 8, 9],
        )
        Q = Fraction
        for i, j in [(0, 8), (1, 9)]:
            rows = []
            equations = {(1, -2, 1), (1, -1, 0), (0, 1, -1), (0, 0, 1)}
            for x, y in phase.old.SIGNS:
                z = phase.weight(i, j, x, y)
                d = []
                for program in [0, 1, 4, 5]:
                    a = [
                        sum(
                            (rows_by_program[program][q] - rows_by_program[0][q]) * z[q]
                            for q in range(16)
                            if q.bit_count() == k
                        )
                        for k in range(3)
                    ]
                    d.append(a)
                for u, v in combinations(d, 2):
                    equations.add(tuple(p - q for p, q in zip(u, v)))
                rows.append(d)
            vals = {}
            for (a, b, c), (d, e, f) in combinations(equations, 2):
                det = b * f - e * c
                if not det:
                    continue
                x = Q(d * c - a * f, det)
                y = Q(a * e - d * b, det)
                if 0 <= y <= x <= 1 and y >= 2 * x - 1:
                    val = sum(
                        s * t * min(a + b * x + c * y for a, b, c in z)
                        for (s, t), z in zip(phase.old.SIGNS, rows)
                    )
                    vals[x, y] = val
            self.assertEqual(len(vals), 11 if i == 0 else 17)
            self.assertTrue(all(v <= -4 * (1 - x) for (x, y), v in vals.items()))

"""Audit the direction, common-clock, signed-transport and mixed-gate panels."""

import json
from math import comb
from pathlib import Path
from unittest import TestCase

from composition.campaign22 import ARCHIVE
from composition.frontier_pilot import laplace
from composition.twentytwo import clocks, fox, phase, recovery, wires


def read(name):
    return json.loads((ARCHIVE / (name + ".json")).read_text())


class Mathematics(TestCase):
    def test_cube(self):
        data = read("wires")
        self.assertEqual(len(data["panels"]), 52)
        self.assertEqual(sum(data["denominator"]), comb(47, 3))
        self.assertEqual(
            [sum(p["gaps"][i] for p in data["panels"]) for i in range(3)], [2, 34, 0]
        )
        for r in [data["star"], *data["extra"]]:
            for n, count, passed, hits, leaves, *_ in r["records"]:
                self.assertEqual(count, comb(n + len(r["types"]) - 4, n - 3))
                self.assertLessEqual(passed, leaves)
                if n < 14:
                    self.assertEqual(hits, 0)
            for win in r["winners"]:
                parts = [wires.x.partition(h) for h in win["shapes"]]
                self.assertEqual(len(parts), 14)
                self.assertEqual(wires.x.w.price(parts, 14), 3)
                # Reconstruct each low-degree prefix by a direct rank convolution.
                for cell, (mass, cap) in enumerate(win["cells"]):
                    p = [1]
                    for i, (c, t, k) in enumerate(win["params"]):
                        f = (
                            [0, k]
                            if i >= 11 and cell >> (i - 11) & 1
                            else [1, t - 1, c - t]
                        )
                        p = recovery.w.convolution(p, f)
                    self.assertEqual((sum(p), sum(p[:15])), (mass, cap))
                visited = set()
                for ideal, k, s, a, d in win["ideals"]:
                    visited.add(tuple(ideal))
                    self.assertEqual(
                        [a, d], list(map(sum, zip(*(win["cells"][j] for j in ideal))))
                    )
                    self.assertEqual(s, (a + d - 1) // d)
                    for bit in (1, 2, 4):
                        if s > 2:
                            self.assertTrue(any(j & bit for j in ideal))
                            self.assertTrue(any(j | bit not in ideal for j in ideal))
                self.assertEqual(len(visited), 19)
        self.assertEqual([r["records"][-1][3] for r in data["extra"]], [157, 125])

    def test_nullity(self):
        r = read("wires")["signs"]
        self.assertEqual(len(r), 327)
        self.assertEqual(sum(len(row) > 2 for row in r), 4)
        choices = [v for v, h in read_archived_menu()]
        self.assertEqual(json.loads(json.dumps(wires.sign_proof(choices))), r)
        # Compare capacity shifts to the product with the first difference.
        for types, *_ in r:
            for i in (0, 2):
                for both, h in enumerate(wires.factors(types, i)):
                    p = [1, 3, 7, 9, 7, 3, 1]
                    q = p
                    for j, (d, v) in enumerate(
                        t for k, t in enumerate(types) if i != k
                    ):
                        q = recovery.w.convolution(
                            q, [1, v, d] if both >> (1 - j) & 1 else [0, 1, 0]
                        )
                    expected = recovery.w.convolution(q, [1, -types[i][0]])
                    self.assertEqual(expected, recovery.w.convolution(p, h))

    def test_four_sections(self):
        """Independent extension of the sign certificate to four free positions."""
        from itertools import combinations_with_replacement, product

        menu = [v for v, _ in read_archived_menu()]
        self.assertLessEqual(max(k for c, r, k in menu), 9)
        types = sorted({(c - r, r - 1) for c, r, k in menu})

        def factors(v, i):
            rows = []
            for bits in product((False, True), repeat=3):
                q = [1, -v[i][0]]
                for (d, u), coloop in zip(v[:i] + v[i + 1 :], bits):
                    q = recovery.w.convolution(q, [0, 1, 0] if coloop else [1, u, d])
                self.assertGreaterEqual(min(q[:3]), 0)
                self.assertLessEqual(max(q[4:]), 0)
                rows.append(q)
            return rows

        S = 256
        mixed = 0
        for v in combinations_with_replacement(types, 4):
            if v[0][0] == v[3][0]:
                continue
            mixed += 1
            low = factors(v, 0)[1:]
            high = factors(v, 3)[:-1]

            def nonnegative(t, x, y):
                for A, B, C, D, E, F, G, H in low:
                    u = (B * y + C * S) * x + D * S**2
                    for j, a in enumerate((E, F, G, H), 3):
                        u = u * t + a * S**j
                    if u < 0:
                        return False
                return True

            def nonpositive(t, x, y):
                bounds = [
                    (((A * y + B * S) * y + C * S**2) * x + D * S**3) * t + E * S**4
                    for A, B, C, D, E, F, G, H in high
                ]
                # The all-cyclic section is compulsory in R. Every other
                # positive contribution has at most nine coloops per set bit.
                return (
                    bounds[0]
                    + sum(
                        9 ** i.bit_count() * max(z, 0)
                        for i, z in enumerate(bounds)
                        if i
                    )
                    <= 0
                )

            def cover(t, x, y, h):
                if t and nonnegative(t, x, y) or nonpositive(t + h, x + h, y + h):
                    return
                self.assertGreater(h, 1, (v, t, x, y))
                d = h // 2
                for i, j, k in product([0, d], repeat=3):
                    if t + i >= x + j >= y + k:
                        cover(t + i, x + j, y + k, d)

            self.assertTrue(nonnegative(64 * S, 0, 0))
            cover(0, 0, 0, 64 * S)
            # At allowance four these linear backgrounds have opposite
            # individual signs. Aggregation across R is essential here.
            if (v[0][0], v[3][0]) == (5, 6):
                p = [20, 157] if v[2][0] == 5 else [5, 39]
                self.assertLess(min(recovery.w.convolution(p, q)[4] for q in low), 0)
                self.assertGreater(
                    max(recovery.w.convolution(p, q)[4] for q in high), 0
                )
        self.assertEqual(mixed, 1307)

    def test_records(self):
        data = read("recovery")
        for a, panel in zip((4, 5), data["panels"]):
            self.assertEqual(json.loads(json.dumps(recovery.panel(a))), panel)
            self.assertEqual(
                [r["wire"] for r in panel["record"]], [a * 6, a * 6, 3, 2, 1, 1]
            )
            # Each independent colour is a forest in the bipartite graph.
            for k in range(3):
                edges = [
                    (i // 6, a + i % 6)
                    for i, c in enumerate(panel["colours"])
                    if c == k
                ]
                while edges:
                    degrees = [x for e in edges for x in e]
                    leaf = next(x for x in degrees if degrees.count(x) == 1)
                    edges = [e for e in edges if leaf not in e]
            self.assertEqual(len({tuple(v) for u, v in panel["state1"]}), 35)
            self.assertEqual(len(panel["state0"]), a * 6)
            for r in panel["pooled"]["costs"]:
                j, c, d = r["cut"]
                self.assertTrue(c * (r["fused"] - 1) < d <= c * r["fused"])
        g = data["grafts"]
        self.assertEqual([v["prefix"][1] for v in g], [0] * 4)
        for key in ("example", "slope_example"):
            _, a, b, c, d, h, v, w = g[2][key]
            self.assertNotEqual(v, w)
            for u, z, out in ((a, b, v), (c, d, w)):
                shapes = {tuple(t): s for t, s in read_archived_menu()}
                parts = [wires.x.partition(shapes[tuple(t)]) for t in (u, z, h)]
                self.assertEqual(out, [wires.x.w.price(parts, j) for j in range(3)])

    def test_tube(self):
        proof = read("fox")["tube"]
        t, base, a, b = fox.x.panel()
        self.assertEqual(fox.f.rank(base + [a, b, proof["third"]]), 16)
        for name, c in zip(("fox_path.txt", "fox_opposite.txt"), proof["chains"]):
            data = [
                list(map(int, index.split()))
                for index in Path(fox.x.__file__)
                .with_name(name)
                .read_text()
                .splitlines()
            ]
            steps = [(p, q) for p, q in zip(data, data[1:]) if len(p) > 25]
            tail = 0
            minima = c["minima"]
            for row in c["intervals"]:
                i, j, r, t, rad, lo, gap = row
                self.assertEqual(i, tail)
                tail = j
                self.assertGreater(min(lo, gap), 0)
                self.assertGreaterEqual(r * 5000, proof["scale"])
                self.assertGreaterEqual(t * 14000, proof["scale"])
            self.assertEqual(tail, fox.D)
            for v in (2, 3):
                k = min(range(len(steps)), key=lambda i: c["intervals"][i][v])
                self.assertEqual(minima[v - 2], c["intervals"][k][v])
                self.assertEqual(
                    fox.certify(*steps[k], c["sign"], proof["third"]), c["intervals"][k]
                )

    def test_factors(self):
        data = read("fox")
        p = data["pencil"]
        self.assertEqual(p["unordered"], 219208299)
        self.assertEqual(len(p["drops"]), 2)
        t, base, *_ = fox.x.panel()
        for u, v, r in p["drops"]:
            self.assertEqual(r, 11)
            # Directly form the twelve linear columns as products with unit forms.
            cols = []
            for w in (u, v):
                for e in recovery.w.identity(6):
                    pair = [
                        w[i - 1] * e[j - 1] + (w[j - 1] * e[i - 1] if i != j else 0)
                        for i, j in t
                    ]
                    cols.append([fox.x.dot(row, pair) for row in base])
            self.assertEqual(fox.f.rank(cols), r)
        self.assertEqual(data["seven"]["by_degree"], [50, 125, 252])

    def test_laws(self):
        data = read("clocks")
        moments = data["bounds"]["tail"]["moments"]
        for i in range(5):
            a, b = laplace(i)
            lo, hi = moments[i]
            self.assertTrue(lo <= b * clocks.M and hi >= a * clocks.M)
        self.assertEqual(
            [c["roots"] for c in data["bounds"]["sign"]],
            [[[26031338167, 26031338168, 1]], [[92121620977, 92121620978, -1]]],
        )
        self.assertEqual(
            data["bounds"]["crossing"][-2:],
            [[28381165853, 28381165854], [28380375243, 28380375244]],
        )
        self.assertEqual(len(data["panels"]), 45)
        for p in data["panels"]:
            self.assertEqual(p, clocks.model(*p["params"], moments))
        for d in data["inverse"]["records"].values():
            self.assertEqual(d["answers"], [sum(d["poly"][: i + 1]) for i in range(7)])
        self.assertEqual(data["inverse"]["places"], 13)
        self.assertEqual(data["gamma"]["cancel"]["convolutions"], 20)
        self.assertEqual(
            clocks.U,
            recovery.w.convolution([0, 0, 2**22 * 16, -(2**22)], [1, -3, 3, -1]),
        )

    def test_clock_matrix(self):
        # Replay the matrix identity from the much coarser archived intervals.
        tail = read("clocks")["bounds"]["tail"]
        rows, moments = tail["weights"], tail["moments"]
        unit = 10**47
        width = 0
        for i, row in enumerate(rows):
            for j in range(len(rows)):
                lo = hi = 0
                for k, weight in enumerate(row):
                    terms = [v * u for v in weight for u in moments[j * k]]
                    lo += min(terms)
                    hi += max(terms)
                self.assertLessEqual(lo, unit * int(i >= j))
                self.assertGreaterEqual(hi, unit * int(i >= j))
                width = max(width, hi - lo)
        # Each of seven weights can widen by two units of 10^-14.
        self.assertLess(width * 10**14, 15 * unit)
        upper = max(sum(max(map(abs, w)) for w in row) for row in rows)
        self.assertLessEqual(upper, tail["gain"][1] * 10**8)
        self.assertLess(2 * upper, 10**27)

    def test_phase(self):
        data = read("phase")
        self.assertEqual(len(data["differences"]), 8)
        self.assertEqual(data["traces"], [[16, 2, 4, 2]] * 2)
        left, right = data["modes"]
        changed = []
        for a, b in zip(left["cases"], right["cases"]):
            if a[4] != b[4]:
                self.assertEqual(a[2], 2)
                self.assertTrue(a[6][1] < b[6][0] or b[6][1] < a[6][0])
                changed.append(a[:3])
        self.assertEqual(changed, data["differences"])
        for sys, d in zip(data["transport"], data["modes"]):
            self.assertEqual(d["failures"], 64)
            self.assertEqual(
                [x + y for x, y in zip(d["pairs"], d["triple"])], d["union"]
            )
            for i, j, k, winners, obs, mixed, value, error in d["cases"]:
                f, g = (data["panel"]["support"][h] for h in (i, j))
                direct = [0] * 5
                for m in phase.D:
                    a = (-1) ** ((m & f).bit_count() + (sys[k][m] & g).bit_count())
                    direct[m.bit_count()] += a
                base = clocks.polynomials(28, 24, 1)[d["fixed"]]
                self.assertEqual(
                    obs,
                    [
                        4 * r * d["denominator"] * v // (comb(4, h) * sum(base))
                        for h, (r, v) in enumerate(zip(direct, base))
                    ],
                )
                self.assertFalse(error[0] <= 0 <= error[1])


def read_archived_menu():
    return json.loads((ARCHIVE.parent / "campaign21" / "wires.json").read_text())[
        "menu"
    ]


class MixedWalsh(TestCase):
    def test_signed_circuits(self):
        from fractions import Fraction

        from composition.twentytwo import walsh

        data = read("walsh")
        self.assertEqual(data["survival"], walsh.survival())
        for tag, cost in [("sum", 56), ("update", 59)]:
            p = data[tag]
            self.assertEqual(p["core"], cost)
            self.assertEqual(len(p["ops"]), cost + 16)
            for j in range(16):
                row = [Fraction(0)] + [Fraction(int(i == j)) for i in range(16)]

                def entry(i):
                    return row[abs(i)] * (1 if i > 0 else -1)

                for u, v, scale in p["ops"]:
                    row.append(
                        entry(u) * Fraction(2) ** scale
                        if scale
                        else entry(u) + entry(v)
                    )
                self.assertEqual(
                    [entry(i) for i in p["outputs"]],
                    [(-1) ** ((j & k).bit_count()) for k in range(16)],
                )
        self.assertEqual(data["supplies"], [600361, 98008])
        c, d = data["controls"]
        self.assertEqual([r[0] for r in c], [r[0] for r in d])
        self.assertEqual(
            [r[0] for r in data["scores"]], [25] + [99] * 8 + [26] + [99] * 4 + [26, 99]
        )

    def test_projected_supplies(self):
        from itertools import product

        from composition.twentytwo import walsh

        lib = walsh.x.library()
        names = sorted({w for b in lib for w in b.address})
        for choice in (0, 14):
            expected, *_, (id, tail, need, omit) = read("walsh")["scores"][choice]
            group = lib[id]
            value = 0
            for j in need:
                if j not in omit:
                    value |= group.deps[names[j]]

            def valid(mask):
                return all(
                    names[i] not in group.deps or (group.deps[names[i]] | mask) != mask
                    for i in omit
                )

            raw = {
                tuple(s * z for z in v): d
                for v, d in group.deps.items()
                for s in (-1, 1)
            }

            def diff(v, w):
                return tuple(x - y for x, y in zip(v, w))

            def pair(v):
                return {
                    d | raw[diff(v, w)] for w, d in raw.items() if diff(v, w) in raw
                }

            options = [pair(names[i]) for i in omit]
            binary = [set(row) for row in options]
            if not choice:
                for j, i in enumerate(omit):
                    options[j] |= {
                        d | r for v, d in raw.items() for r in pair(diff(names[i], v))
                    }
            else:
                u, v = [names[i] for i in omit]
                options.append(
                    set().union(
                        *(
                            pair(t)
                            for sign in (-1, 1)
                            if (t := diff(u, [sign * x for x in v])) in names
                            or tuple(-x for x in t) in names
                        )
                    )
                )
            self.assertEqual(
                min(
                    tail + (value | a | b | c).bit_count()
                    for a, b, c in product(*options)
                    if valid(value | a | b | c)
                    and (
                        choice
                        or sum(m not in r for m, r in zip((a, b, c), binary)) <= 1
                    )
                ),
                expected,
            )

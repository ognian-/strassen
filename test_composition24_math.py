"""Cross-check the Campaign XXIV arithmetic archives independently."""

import json
from collections import Counter
from fractions import Fraction
from itertools import product
from math import comb, prod
from unittest import TestCase

from composition.campaign24 import ARCHIVE
from composition.twentyfour import fox, phase, recovery, walsh, wires


def get(p):
    return json.loads((ARCHIVE / (p + ".json")).read_text())


class Arithmetic(TestCase):
    def test_wires(self):
        data = get("wires")
        search = data["search"]
        self.assertEqual([r[-1] for r in search["records"]], [0] * 10 + [1, 520])
        for n, num, *_ in search["records"]:
            self.assertEqual(num, comb(32 + n - 5, 32))
        # Recover ideals by all antichains of the four-dimensional cube.
        small = [()]
        for t in range(16):
            small.extend(
                a + (t,) for a in list(small) if not any(s & t == s for s in a)
            )
        down = [
            sum(1 << j for j in range(16) if any(j & t == j for t in a)) for a in small
        ]
        ideals = [u + (v << 16) for u in down for v in down if u and not v & ~u]
        self.assertEqual(len(ideals), 7580)
        factors = set()
        for u in ideals:
            group = {i for i in range(32) if u >> i & 1}
            for h in (1, 2, 4, 8, 16):
                if not any(i & h for i in group) or all(i | h in group for i in group):
                    factors.add(u)
        self.assertEqual(factors, set(search["masks"]))
        for rec in data["replay"]:
            if not isinstance(rec, dict):
                continue
            extra = {}
            for mask in ideals:
                excess = sum(
                    d - 2 * c for i, (d, c) in enumerate(rec["cells"]) if mask >> i & 1
                )
                if excess > 0:
                    extra[mask] = excess
            self.assertEqual(dict(rec["extra"]), extra)
            self.assertFalse(factors & extra.keys())
            self.assertEqual(rec["flow"]["price"], 3)
            self.assertEqual(rec["flow"]["box"], 2)
        self.assertEqual(dict(data["replay"][0]["extra"])[65815], 1858651689458)
        self.assertEqual(
            [sum(r[k] for r in data["signs"]) for k in (1, 2)], [412674, 64104]
        )
        self.assertFalse(any(row[-1] for row in data["signs"]))

    def test_mixed_sections(self):
        data = get("wires")
        # Directly insert log-concave binomial polynomials and evaluate all
        # coefficient signs at once. Extremal coloop multiplicities included.
        menu = Counter()
        for c, r, k in wires.x.menu():
            menu[c - r, r - 1] = max(k, menu[c - r, r - 1])
        for v, *_ in data["signs"][::515]:
            mass = []
            for q in (v[1:], v[:-1]):
                d = v[0 if q == v[1:] else -1][0]
                terms = []
                for mask in range(32):
                    a = [comb(7, j) * 3**j for j in range(8)]
                    for i, (e, u) in enumerate(q):
                        t = [0, menu[e, u], 0] if mask >> i & 1 else [1, u, e]
                        a = [
                            sum(
                                a[k - j] * c
                                for j, c in enumerate(t)
                                if 0 <= k - j < len(a)
                            )
                            for k in range(len(a) + 2)
                        ]
                    terms.append([x - d * y for x, y in zip(a + [0], [0] + a)])
                mass.append(list(zip(*terms)))
            for low, high in zip(*mass):
                self.assertTrue(
                    min(low[1:]) >= 0
                    or high[0] + sum(max(x, 0) for x in high[1:-1]) <= 0
                )

    def test_record_maps(self):
        d = get("recovery")
        for ids, host, num, maps in d["compatible"]:
            m, _, n = d["blocks"][host]["shape"]
            self.assertEqual(m, 4)
            self.assertEqual(num, 12 * n)
            joint = set()
            lookup = {}
            for i, local in zip(ids, maps):
                axes = d["charts"][i][3]
                joint.update(product(*[[tuple(a) for a in u[0]] for u in axes]))
                for dim, (groups, spec) in enumerate(zip(axes, local)):
                    for j, (members, (k, order)) in enumerate(zip(groups, spec)):
                        self.assertEqual(
                            [d["charts"][host + 2][3][dim][k][u] for u in order],
                            members,
                        )
                        self.assertEqual(lookup.setdefault((dim, j), k), k)
            self.assertEqual(len(joint), num)
        self.assertEqual(
            [p["separate_prices"] for p in d["blocks"]],
            [[30, 4, 2, 1], [36, 4, 2, 1], [60, 6, 2, 1], [72, 7, 2, 1]],
        )

    def test_records_inverse(self):
        for p in get("recovery")["blocks"]:
            keys = list(product(*map(range, p["shape"])))
            local = [[recovery.ROWS[j][i] for j, i in enumerate(t)] for t in keys]
            vals = [
                [
                    prod(comb(b, a) for u, v in zip(row, col) for a, b in zip(u, v))
                    for col in local
                ]
                for row in local
            ]
            for b, job in [(i, r[2]) for i, r in enumerate(p["separate"])] + [
                (1, p["fused"])
            ]:
                for labels, active, rows in job["programs"]:
                    for i, row in zip(labels, rows):
                        for j in labels:
                            self.assertEqual(
                                sum(v * vals[k][j] for k, v in row), int(i == j)
                            )
                used = set()
                targets = Counter()
                for ell, h, y, code in job["ops"]:
                    names, active, rows = job["programs"][code]
                    for s in range(216) if job["alllevels"] else [h]:
                        dest = s if job["alllevels"] else y
                        self.assertNotIn((ell, s), used)
                        used.add((ell, s))
                        targets.update((j, dest) for j in names)
                        threshold = b + sum(bool(j) for j in recovery.H[dest])
                        for r in active:
                            self.assertLessEqual(
                                sum(
                                    (5 + sum(w) + j) // 6
                                    for w, j in zip(local[r], recovery.H[s])
                                ),
                                threshold,
                            )
                self.assertEqual(len(used), job["slots"])
                self.assertEqual(set(targets.values()), {1})
                self.assertEqual(len(targets), 216 * len(keys))

    def test_fox(self):
        qs = get("fox")
        self.assertEqual([r["point"][0] for r in qs["planes"]], [58221, 60027, 22498])
        for r in qs["planes"]:
            c = r["witness"]
            p = c["p"]
            u = r["plane"] + c["ext"]
            self.assertEqual(r["same"], [6, 6, 6])
            self.assertEqual(r["intersect"], [11, 11, 11])
            self.assertEqual(fox.rank(u, p), 6)
            self.assertEqual(sum(j[1] for j in r["tally"]), 10701)
            self.assertTrue(all(j[-1] == 11 for j in r["drops"]))
            prod_index = [(i, j) for i in range(3) for j in range(i, 6)]
            data = []
            for i, j in prod_index:
                data.append(
                    [
                        sum(x * y for x, y in zip(col, u[j]))
                        for col in zip(*fox.image(u[i]))
                    ]
                )
            self.assertEqual(fox.rank(data, p), 13)
            for x in c["pencil"]:
                self.assertTrue(
                    all(sum(i * j for i, j in zip(x, v)) % p == 0 for v in zip(*data))
                )
            # Evaluate the binary forms on a complete affine line. The degrees
            # 3 and 5 are smaller than p, so these checks determine them.
            for t in range(p):
                e = {pair: a + t * b for pair, a, b in zip(prod_index, *c["pencil"])}
                v = [
                    e[i, 3] * e[j, 4] - e[j, 3] * e[i, 4]
                    for i, j in ((1, 2), (2, 0), (0, 1))
                ]
                for k, s in [
                    ("cubic", sum(x * e[i, 5] for i, x in enumerate(v))),
                    (
                        "quintic",
                        sum(e[i, j] * v[i] * v[j] for i, j in prod_index if j < 3),
                    ),
                ]:
                    self.assertEqual(
                        sum(x * t**j for j, x in enumerate(c[k])) % p, s % p
                    )
            # Distinct univariate factors, also checking the point at infinity.
            a, b = c["quintic"].copy(), c["cubic"].copy()
            self.assertTrue(a[-1] or b[-1])
            while b:
                while b and not b[-1]:
                    b.pop()
                if not b:
                    break
                while len(a) >= len(b):
                    z = a[-1] * pow(b[-1], -1, p)
                    for i, j in enumerate(reversed(b)):
                        a[-i - 1] = (a[-i - 1] - z * j) % p
                    a.pop()
                a, b = b, a
            self.assertEqual(len(a), 1)
        self.assertEqual(qs["seven"]["by_degree"], [50, 125, 252])

    def test_clocks(self):
        d = get("clocks")
        self.assertEqual(d["controls"], [1, 2, 7])
        self.assertEqual([len(q["rows"]) for q in d["minors"]], [7, 7, 3, 4])
        self.assertTrue(
            all(n["interval"][0] * n["interval"][1] > 0 for n in d["minors"])
        )
        self.assertEqual(d["first"]["map/sep/1"], [1, [0, 0]])
        p = get("recovery")["blocks"]
        self.assertTrue(all(row["fused_prices"][1:] == [2, 2, 1] for row in p))
        centres = []
        for r in p:
            h = r["hist"]
            centres.append(
                [
                    sum(Fraction((a + b) * v, 2 * sum(h)) for (a, b), v in zip(row, h))
                    for row in d["K"]
                ]
            )
        for mask, ids, host, (lo, hi), events in d["events"]:
            cols = [v for i, v in enumerate(centres) if mask >> i & 1]
            critical = max((max(a) - min(a)) / 2 for a in zip(*cols))
            self.assertLessEqual(lo, critical)
            self.assertGreaterEqual(hi, critical)
        self.assertEqual(d["first"]["histogram"][0], 12)
        self.assertTrue(all(t[2:4] == [3, 2] for t in d["tails"]))

    def test_joint_orders(self):
        q, v = phase.c.population(23023, 16)
        inputs = phase.c.batch(q + v)
        for key, panel in get("phase")["jones"].items():
            f, w, z = phase.c.intervene(inputs, 3, int(key))
            trees = [dict(zip(r[2::2], r[3::2])) for r in panel["ties"]]
            for label, tab in panel["tests"].items():
                a, b = map(int, label.split("/"))
                self.assertEqual(
                    sum(r[2] for r in tab["faces"]),
                    (10 if key == "0" else 18) if label == "2/2" else 1,
                )
                for ids, row, common, g, d in tab["faces"]:
                    active = [trees[i] for i in row]
                    # Count the actual common schedules via simultaneous edges,
                    # independent of comparing scalar minima.
                    sizes = {(1 << 14) - 1: 1}
                    for s in reversed(active[0]):
                        m = active[0][s]
                        for g0 in active[1:]:
                            m &= g0.get(s, 0)
                        sizes[s] = sum(
                            sizes[s | 1 << j] for j in range(14) if m >> j & 1
                        )
                    self.assertEqual(sizes[0], panel["ties"][row[0]][0] * common)
                if label != "2/2":
                    continue
                for cell in [0, tab["samples"][4]]:
                    ids, row, common, g, d = tab["faces"][cell]
                    point = list(map(sum, zip(*(tab["vertices"][i] for i in ids))))
                    weights = [
                        v * point[phase.DEG[i]]
                        for i, v in enumerate(phase.prev.weight(a, b, -1, -1))
                    ]
                    weighted = (
                        f,
                        w,
                        [
                            [weights[i % 16] * x for x in line]
                            for i, line in enumerate(z)
                        ],
                    )
                    price, order, count = phase.prev.p.j.exact(
                        14, phase.prev.p.prices_from_groups(weighted)
                    )
                    n, t, *_ = panel["ties"][row[-1]]
                    self.assertEqual([list(order), count], [panel["orders"][t], n])
                    self.assertEqual(phase.c.direct(weighted, order), price)

    def test_common_programs(self):
        panel = get("phase")["walsh"]
        self.assertEqual(sum(len(r["pairs"]) for r in panel.values()), 56)
        charges = [s[-1] for s in phase.prev.walsh(False)["programs"]]
        for key, tab in panel.items():
            a, b = tab["pairs"][-1]
            for ids, ties, common, g, d in tab["faces"]:
                u, x, y = map(sum, zip(*(tab["vertices"][i] for i in ids)))
                costs = []
                frozen = []
                masks = []
                for s, t in [(0, 0), *phase.SIGNS]:
                    co = [
                        z * (u, x, y)[phase.DEG[j]]
                        for j, z in enumerate(phase.prev.weight(a, b, s, t))
                    ]
                    c = [sum(x * y for x, y in zip(row, co)) for row in charges]
                    costs.append(min(c))
                    frozen.append(c[0])
                    masks.append(sum(1 << j for j, t in enumerate(c) if t == min(c)))
                self.assertEqual(masks, ties)
                self.assertEqual(
                    4 * costs[0] - sum(costs[1:]),
                    sum(a * b for a, b in zip(g, (u, x, y))),
                )
                delta = sum(
                    s * t * (a - b)
                    for (s, t), a, b in zip(phase.SIGNS, costs[1:], frozen[1:])
                )
                self.assertEqual(delta, sum(i * j for i, j in zip(d, (u, x, y))))
                self.assertLessEqual(delta, -4 * (u - x))
            self.assertEqual(
                [tab["faces"][j][2] for j in tab["samples"]],
                [0] * (5 if a & 1 else 4) + [1] * (2 if a & 1 else 3),
            )

    def test_mixed_circuits(self):
        for tag, p in walsh.circuits().items():
            self.assertEqual(p["core"], dict(parent=63, partner=59, attain=56)[tag])
            values = [None] + [
                tuple(2 * int(i == j) for j in range(16)) for i in range(16)
            ]

            def val(i):
                return [x if i > 0 else -x for x in values[abs(i)]]

            for a, b, k in p["ops"]:
                if not k:
                    r = [u + v for u, v in zip(val(a), val(b))]
                elif k > 0:
                    r = [2 * x for x in val(a)]
                else:
                    self.assertTrue(all(x % 2 == 0 for x in val(a)))
                    r = [x // 2 for x in val(a)]
                values.append(r)
            for i, j in enumerate(p["outputs"]):
                self.assertEqual(
                    val(j), [2 * (-1) ** ((i & m).bit_count()) for m in range(16)]
                )
            self.assertEqual([k for a, b, k in p["ops"][-16:]], [1] * 16)
            if tag == "attain":
                self.assertEqual(
                    p["ops"][:4], [(1, 9, 0), (1, -9, 0), (17, -2, 0), (19, -10, 0)]
                )
                lib = walsh.x.library()[241]
                self.assertIn((511, 509), walsh.x.boundaries(lib.p))
                self.assertEqual(
                    walsh.x.tail(lib, 511, 509) + walsh.x.tail(lib, 255, 255) + 4 - 3,
                    56,
                )

    def test_literal_correction(self):
        # The same circuit can charge gate four to the plus crossing.
        # Its matching component is local and is missing on both raw arms.
        lib = walsh.x.library()[241]
        available = {w for _, w in lib.wire[:8]}
        first = lib.wire[8][1]
        self.assertNotIn(first, available)
        self.assertIn(first, walsh.x.interface(lib, 509))
        root = lib.wire[0][1]
        self.assertNotEqual(first, root)
        self.assertEqual(list(first), [a - b for a, b in zip(root, lib.wire[1][1])])
        p = walsh.circuits()["attain"]
        self.assertEqual(p["ops"][3], (19, -10, 0))
        data = get("walsh")
        self.assertEqual(
            [data["producers"], data["labels"], data["boundaries"], data["interfaces"]],
            [242, 173, 350457, 170288],
        )
        self.assertEqual(len(data["join"]), 11)
        self.assertEqual(data["sets"][0], 348332)
        self.assertTrue(all(r[-1] == 0 for r in data["join"]))
        self.assertEqual(sum(r[1] for r in data["join"]), data["projection"][-1][5])
        self.assertEqual(json.loads(json.dumps(p)), data["examples"]["attain"])
        self.assertEqual(len(data["caps"]), 176)
        for t, m, b, c, d, lo, hi in data["caps"]:
            self.assertLessEqual(b - min(lo, hi), 29)
            args = data["models"][t]
            for u, v, cap in [(args[1], args[2], c), (args[2], args[1], d)]:
                # Close all credit equalities together. An opposite symbol
                # with no local match may take one extra correction.
                u, v = u.split(), v.split()
                classes = [{i} for i in set(u + v)]
                for i in range(4):
                    if m >> i & 1:
                        groups = [q for q in classes if q & {u[i], v[i]}]
                        classes = [q for q in classes if q not in groups] + [
                            set.union(*groups)
                        ]
                lengths = []
                for group in classes:
                    vals = [len(n) for n in group if n in u]
                    k = (
                        min(vals)
                        if vals
                        else max(1 + len(a) for a, b in zip(u, v) if b in group)
                    )
                    if k > 1:
                        lengths.append(k)
                supply = sorted(map(int, str(cap)), reverse=True)
                self.assertLessEqual(len(lengths), len(supply))
                self.assertTrue(
                    all(a <= b for a, b in zip(sorted(lengths, reverse=True), supply))
                )

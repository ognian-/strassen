"""Campaign XLVII. Replay archive witnesses without external tree checkouts."""

import json
import unittest
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import comb

from composition.campaign47 import ARCHIVE, PANELS, run
from composition.fortyseven.common import get, past


def z(k):
    return past(47, k)


class Campaign47(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(set(PANELS), {p.stem for p in ARCHIVE.glob("*.json")})
        for name in PANELS:
            self.assertTrue(z(name), name)

    def test_intervals(self):
        self.assertEqual(json.loads(json.dumps(run("geometry", {}))), z("geometry"))
        self.assertFalse(z("geometry")["gaps"])
        lo = 62
        for a, b, (n, h, count) in z("geometry")["intervals"]:
            self.assertEqual(a, lo)
            self.assertTrue(h < 0 and count == 0)
            lo = b + 1
        self.assertEqual(lo, 100000)
        self.assertEqual(len(get("geometry")[2][1]), 61)

    def test_morse(self):
        for row in z("morse"):
            labels = {v: (a, b) for v, a, b in row["labels"]}
            coeff = {m: F(a) for m, a in row["walsh"]}
            self.assertTrue(all(m.bit_count() in (0, 2, 4) for m in coeff))
            self.assertEqual(len(row["approx"]), 8)
            self.assertEqual(
                len(set(a for v, (a, b) in labels.items() if v in row["approx"])), 2
            )
            for x in labels:
                self.assertEqual(
                    sum(a * (-1) ** ((x & m).bit_count()) for m, a in coeff.items()),
                    row["fee"],
                )
            for i, (moves, rem) in enumerate(row["collapse"]):
                cells = set(map(tuple, row["cells"]))
                for a, b in moves:
                    x, m = a
                    up = {
                        (x & ~(1 << j), m | 1 << j)
                        for j in range(row["dim"])
                        if not m >> j & 1
                    }
                    self.assertEqual(up & cells, {tuple(b)})
                    self.assertIn(tuple(a), cells)
                    if i:
                        t, k = b
                        self.assertEqual(
                            len({l[i - 1] for v, l in labels.items() if v & ~k == t}), 1
                        )
                    cells.remove(tuple(a))
                    cells.remove(tuple(b))
                self.assertEqual(cells, set(map(tuple, rem)))
                self.assertEqual(sum((-1) ** m.bit_count() for x, m in cells), 1)
                if i != 1:
                    self.assertEqual(len(cells), 1)
        self.assertEqual(
            sum(a != b for r in z("morse") for _, _, _, a, b, _ in r["perturb"]), 3
        )

    def test_rdics(self):
        r = z("rdic")
        self.assertEqual(r["check"][:2], [45071, 33])
        self.assertEqual(len(r["triples"]), 68)
        self.assertEqual(min(t[-1][1] for t in r["triples"]), 34)
        for *_, s, t, u, h in r["squares"]:
            self.assertEqual(h, 34 + u[1] - s[1] - t[1])
        self.assertEqual(sum(t[-1] != 0 for t in r["squares"]), 99)
        self.assertEqual(min(t[-1] for t in r["squares"]), -19)

    def test_curvature(self):
        from composition.fortyseven.curvature import transport

        self.assertEqual(
            transport(
                [0, 1],
                [0, 1, 2],
                {(x, y): abs(x - y) for x in range(2) for y in range(3)},
            ),
            F(1, 2),
        )
        graphs = run("curvature", {})["graphs"]
        self.assertEqual(graphs, z("curvature")["graphs"])
        for r in graphs:
            self.assertEqual(r["trials"][-2:], [r["possible"]] * 2)
        for g, h, x, y in z("curvature")["stars"]:
            self.assertLessEqual(abs(y[1]), abs(x[1]) + 1e-12)

    def test_gate_squares(self):
        hits = z("bridge")["gates"]
        for j, r in hits:
            self.assertEqual(r["mixed_sum"], -r["coupled"])
        self.assertEqual(sum(t["squares"] for j, t in hits), 3106)

    def test_schedules(self):
        from composition.fortyseven.compiler import parents, physical

        for (e, p), (t, r) in zip(parents(), z("compiler"), strict=True):
            self.assertEqual(list(e), t)
            out = [physical(p, r["order"], k) for k in (14, 15)]
            self.assertEqual(out, r["bills"])
            self.assertEqual([sum(t[i] for t in out) for i in [0, 1]], [81, 17])
            self.assertEqual(r["excluded"], 16)
        data = z("eml")
        self.assertEqual(len(data["edits"]), 110)
        for G in data["floors"]:
            self.assertEqual(len(G), 98)
            for j, r, p, w in G:
                self.assertEqual(r[1:], p[-3:])
        self.assertEqual(len(z("trace")["trials"]), 26)
        for s, c, x, reads, u in z("trace")["control"]:
            self.assertTrue(u)
            self.assertLessEqual(c, x[-1])
        self.assertEqual([r[1] for r in z("trace")["control"]], [104, 104, 104, 105])

    def test_rival(self):
        from composition.fortyseven.rival import events, graph

        r = z("rival")[3]
        self.assertEqual(r[:2], [9, 27])
        E = [events(s, 9, 27, g[1]) for s, g in zip((-1, 1), get("rival")["data"])]
        for j, (start, x, y) in enumerate(r[-1]):
            x = tuple(x)
            y = tuple(y)
            self.assertEqual(dict(E[j])[x[1], y[1], x[2], y[2]] <= start, True)
            for t in [start, r[3]]:
                C, H = graph(E[j], t, range(25), range(23))
                self.assertIn((x, y), H)
                V, _ = graph(E[1 - j], t, range(25), range(23))
                self.assertNotEqual(V[x], V[y])

    def test_collatz(self):
        r = z("collatz")
        self.assertEqual(r["bracket"], [126497, 126498])
        a, b = r["endpoints"]
        self.assertTrue(all(x >= y for x, y in zip(a, b)))
        self.assertEqual(
            [i for i, y in enumerate(b) if i % 3 and i % 9 != 7 and y <= 10**15],
            r["first"],
        )

    def test_signing(self):
        old = past(45, "boxes4")
        good = set(old["singletons"] + old["corrections"])
        for E, (n, k, (_, negative, B, m, bits)) in z("signed")["by_support"]:
            self.assertTrue(any(x.bit_count() > 1 for t in B for x in t))
            c = Counter()
            u = 0
            for b in B:
                terms = []
                for j, q in enumerate(b):
                    v = []
                    for i in range(4):
                        if q >> i & 1:
                            if j < 2 and not v:
                                v.append((i, 1))
                            else:
                                v.append((i, (-1) ** (m >> u & 1)))
                                u += 1
                    terms.append(v)
                for (i, x), (j, y), (h, t) in product(*terms):
                    c[16 * i + 4 * j + h] += x * y * t
            self.assertEqual(u, bits)
            self.assertEqual({i for i in range(64) if c[i] != int(i in good)}, set(E))
            self.assertEqual(sum(abs(c[i] - int(i in good)) for i in range(64)), 3)

    def test_variations(self):
        r = z("variations")
        self.assertEqual(len(r["mandatory"]), 8)
        for cut, (v, k, B) in r["mandatory"]:
            self.assertEqual(len(B), 10)
            self.assertEqual(
                [x for x in get("variations")["banned"] if set(x) <= set(B)], [cut]
            )
        self.assertEqual(r["trials"][0][0], -1)

    def test_transport(self):
        from composition.fortyseven.transport import profile

        r = z("transport")
        for _, (k, n, s, U, h) in r["failures"][1:3]:
            self.assertEqual([profile(t) for t in U], h)
            self.assertNotEqual(*h)
        self.assertEqual(min(t[2] for t in r["shared"]), 26)

    def test_rank(self):
        from composition.twentyeight.double import tensor

        r = z("split")
        self.assertEqual(*map(tensor, r["example"]))
        self.assertIsNone(r["winner"])
        g = z("wires")
        self.assertEqual(len(g), 25)
        self.assertEqual(sum(any(t[3] for t in rows) for rel, p, rows in g), 8)
        for rel, p, rows in g:
            self.assertEqual(len(rows), 85)
            if not p:
                self.assertFalse(any(t[3] for t in rows))

    def test_rational_cases(self):
        rows = run("wires", {})
        self.assertEqual(json.loads(json.dumps(rows)), z("wires"))
        self.assertEqual(sum(r[1] for _, _, g in rows for r in g), 102000)

    def test_disk(self):
        data = run("disk", {})
        for a, b in zip(data["errors"], z("disk")["errors"], strict=True):
            self.assertAlmostEqual(a, b, places=7)
        self.assertEqual(data["errors"][:2], [353, 181])
        self.assertLess(data["errors"][-1], data["errors"][-2])
        r = z("rdic")["predictions"]
        self.assertEqual(sum(x == y for h, x, y in r), 74)
        self.assertEqual(sum(abs(x - y) for h, x, y in r), 170)

    def test_flagged(self):
        t = z("trace")
        self.assertEqual(t["flag"], 21)
        self.assertEqual([x[1] for x in t["flagged"]], [104, 104])
        for _, _, e, _, J in t["control"] + t["flagged"]:
            self.assertTrue(any(not r[5] for r in J))
        self.assertEqual(t["control"][0][-1][0][-2:], [11, 6])

    def test_jets(self):
        w = z("jets")[-1]
        self.assertEqual([t[-1][-1] for t in w[2:4]], [13, 7])
        self.assertNotEqual(w[1][7], w[1][13])

    def test_fox(self):
        r = z("fox")
        self.assertGreater(F(r["checks"][-1][0]), F(get("fox")[-1]["upper"]))
        self.assertIsNone(r["checks"][-1][1][3])
        self.assertEqual(len(r["choice"]), 7)
        self.assertTrue(all(s == [15, 23] for u, i, s in r["tight"]))

    def test_pins(self):
        p = z("pins")
        self.assertEqual(sum(a for a, s, r in p["trials"]), comb(92, 16))
        self.assertEqual(sum(a for a, s, r in p["trials"] if r), comb(91, 15))
        self.assertIn(-1, p["proof"][-1])
        self.assertTrue(all(r[-1] for j, n, r in p["both"]))

    def test_panels(self):
        self.assertEqual(sum(n for k, n, e in z("walsh")), 576)
        self.assertEqual(sum(bool(x[-1]) for x in z("menus")["context"]), 126)
        self.assertEqual(sum(t[3] for q in z("clocks") for t in q[-1]), 0)
        self.assertEqual(
            next(k for k, u, v, r in z("phase") if len(r["parts"]) < 3), 41
        )
        self.assertEqual(len(z("incidence")["held"]), 80)
        self.assertTrue(all(t[-1] == 1 for t in z("rotations")))
        self.assertEqual(z("stores")[2:4], [774, 0])
        self.assertEqual(z("dispatch")[-1][2], [[4, 232, 4]])
        self.assertEqual(
            [
                sum(max(x) <= 14 for r in z("harmonics") for x in r[-1][i][-1])
                for i in range(3)
            ],
            [0, 51, 51],
        )
        self.assertEqual(z("meta")["crossing"], 17)

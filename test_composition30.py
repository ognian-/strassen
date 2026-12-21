"""Audit XXX certificates independently of the long searches."""

import json
import unittest
from collections import Counter
from itertools import combinations

from composition.campaign30 import ARCHIVE, PANELS, render, run
from composition.thirty.attachments import spine
from composition.thirty.common import old
from composition.twentyeight import fox
from composition.twentyeight.steering import verify
from composition.twentynine import rdic


def data(k):
    return json.loads((ARCHIVE / (k + ".json")).read_text())


class Campaign30(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(len(set(PANELS)), 37)
        for k in PANELS:
            self.assertTrue(data(k))
            self.assertEqual(
                render(data(k)) + "\n", (ARCHIVE / (k + ".json")).read_text()
            )

    def test_replay(self):
        for k in ("ranks", "fold", "cones", "eml", "sensors"):
            with self.subTest(k=k):
                self.assertEqual(json.loads(render(run(k, {}))), data(k))

    def test_clocks_and_join(self):
        for r in data("attachments")["cuts"]:
            roots = [spine(y) for _, y in r["rows"]]
            cut, tail = r["cut"]
            self.assertLessEqual(cut + tail, r["clock"])
            pairs = []
            for x, v in r["rows"]:
                self.assertEqual(x % 6, 3)
                self.assertLess(x, 6 * 3 ** r["t"])
                q = spine(x)
                self.assertEqual((q[v], q[1]), (cut, cut + tail))
                pairs.append([min(q[z] for z in q.keys() & a.keys()) for a in roots])
            for d, n, z, m in r["lag"]:
                hist = Counter(tuple(t <= cut + d for t in row) for row in pairs)
                self.assertEqual(
                    (len(hist), sum(v * v for v in hist.values()), max(hist.values())),
                    (n, z, m),
                )
            self.assertTrue(
                all(
                    (u <= cut) == (i == j)
                    for i, row in enumerate(pairs)
                    for j, u in enumerate(row)
                )
            )

    def test_trits(self):
        for k in range(2, 8):
            hist = Counter()
            for v in range(1, 3**k):
                if v % 3 == 0:
                    continue
                seq = []
                for _ in range(k - 1):
                    a = 2 if v % 3 == 1 else 1
                    v = ((v << a) - 1) // 3
                    seq.append(v % 3)
                    if not v % 3:
                        v = 4 * v + 1
                hist[tuple(seq)] += 1
            self.assertEqual(len(hist), 3 ** (k - 1))
            self.assertEqual(set(hist.values()), {2})
        for row in data("attachments")["tests"]:
            self.assertEqual(sum(v for i, v in row["hist"]), row["templates"] - 1)
            self.assertLess(row["rank_max"], row["workspace"])

    def test_positive_collisions(self):
        bank = fox.bank() + [[int(i == j) for i in range(21)] for j in (0, 15)]
        for a, b, ls, j, (u, v, w, z, q) in data("cones")["examples"]:
            self.assertGreater(min(u + v + w + z), 0)
            for x, y in zip((u, w), (v, z)):
                self.assertEqual(len(x), len(y))
            diff = [
                sum(
                    u[i] * v[j] - w[i] * z[j]
                    for i, j in {(x - 1, y - 1), (y - 1, x - 1)}
                )
                for x, y in fox.x.f.MONOMIALS
            ]
            self.assertEqual(diff, q)
            self.assertEqual(
                [i for i, h in enumerate(bank) if sum(x * y for x, y in zip(h, q))], ls
            )
            self.assertLessEqual(len(ls), 4)
        self.assertEqual(sum(n for k, n in data("fox")["counts"]), 14076)
        self.assertEqual(
            [len(data("cones")[k]) for k in ("positive", "closed", "open")],
            [6, 144, 393],
        )

    def test_basis_and_products(self):
        v = data("variations")
        self.assertEqual(sum(n for _, n, p in v["occurrences"]), 8 * v["count"])
        self.assertEqual(sum(n * p for _, n, p in v["occurrences"]), v["total_bits"])
        self.assertEqual(
            sum(p for j, n, p in v["occurrences"] if j in v["example"]), v["min_bits"]
        )
        r = data("schedules")
        verify(r["example"])
        self.assertEqual(sum(t[2] for t in r["rows"]), 52992)
        self.assertTrue(all(a <= b < c for _, _, _, a, b, c, *_ in r["rows"]))
        self.assertEqual(
            len(set(t[0] for t in r["rows"])), len(old("boundary")["winners"])
        )
        self.assertTrue(all(not w for _, _, _, w in data("matrix")["scan"]))
        c = data("triples")
        self.assertEqual(sum(c["sizes"].values()), sum(z[2] for z in c["records"]))
        self.assertEqual(c["coverage"]["sample"], 7097)
        self.assertFalse(c["hits"] or c["small"])

    def test_faults(self):
        for q, k, n, words in data("disclosure")["codes"]:
            self.assertEqual(len(words), k)
            for a, b in combinations(words, 2):
                self.assertGreaterEqual(sum(u != v for u, v in zip(a, b)), 3)
        for v in data("digits"):
            edges, n, w = v["separate"]
            self.assertTrue(all(x & w for x in edges))
            self.assertEqual(w.bit_count(), n)
            self.assertEqual(n, 99)
        self.assertEqual(max(max(z) for z in data("packing")["rows"]), 9)
        self.assertEqual(sum(z[2] > z[3] for z in data("sensors")["damaged"]), 204)

    def test_prices(self):
        r = data("optics")["optical"]
        self.assertEqual(r["pair"][:2], [-2556, 17])
        self.assertEqual(len(data("jones")["results"]), 6)
        for row in data("jones")["results"]:
            self.assertFalse(row["counts"] or row["unresolved"])
        self.assertEqual(data("knots")["cycles"]["bound"], 11456)
        self.assertEqual(max(x[0] for x in data("returns")["boxes"]), 1602)
        for r in data("eml"):
            u = set(r["bank"])
            for path in r["paths"]:
                self.assertTrue(u.isdisjoint(path))
                u.update(path)
            self.assertEqual(r["fresh"][1] - r["upper"][1], 27)
            self.assertEqual(len(r["bank"]) + len(r["paths"]) + 1, 37)
        self.assertTrue(all(r[0] == r[1] for d, rs in data("marks") for r in rs))
        self.assertEqual(data("stock")["counts"]["selected"], 2346)

    def test_three_reset_tables(self):
        # Reconstruct the controller without the search, checking full
        # successor containment even for destinations with only one state.
        rows, offers, opt = rdic.engine(3)
        physical = rdic.reach(rows, offers, credits=3)
        roles = {}
        for (k, i), bits in physical.items():
            group = roles.setdefault((k, -1), [0, 0, 0, 0])
            for j, b in enumerate(bits):
                group[j] |= b
        for label, keys, size in [
            (0, physical, 55342),
            (1, roles, 44725),
        ]:
            panel = data("rdic")[label]
            tables = {k: [g] for k, g in keys.items()}
            for k, i, bits, why, z, _ in panel["blocks"]:
                k = tuple(k)
                self.assertEqual(keys[k, i], bits)
                self.assertEqual(len(z), 1 + bool(why))
                if len(z) == 2:
                    self.assertEqual([a | b for a, b in zip(*z)], bits)
                tables[k, i] = z
            self.assertEqual(sum(map(len, tables.values())), size)
            arcs = 0
            for (k, i), blocks in tables.items():
                for block in blocks:
                    r = next(j for j, b in enumerate(block) if b)
                    self.assertTrue(all(b % (1 << opt(k, r)[0]) == 0 for b in block))
                    for x, c, u, v, ts in offers(k):
                        live = [((b >> d) << d) >> c for d, b in zip(ts, block)]
                        if not any(live):
                            continue
                        arcs += 1
                        if u:
                            self.assertEqual(live[0], 0)
                        for y, actual in [(u, live[1:] + [0]), (v, live)]:
                            if y:
                                self.assertTrue(
                                    any(
                                        all(not a & ~b for a, b in zip(actual, h))
                                        for h in tables[y, i]
                                    )
                                )
            self.assertEqual(arcs, panel["counts"]["questions"])

    def test_exact_fox_price(self):
        from fractions import Fraction
        from itertools import permutations
        from math import prod

        p = data("repairs")
        self.assertEqual(p["bound"], 8)
        self.assertEqual(len(p["examples"]), 2)
        r = data("separation")
        bank = fox.bank()
        self.assertEqual(len(r["rays"]), 47)
        # Work directly on all 22 surviving measurement rows modulo a
        # different prime. Check every null direction over the integers.
        for rep in r["repairs"]:
            full = bank + [[int(j == i) for j in range(21)] for i in rep["extra"]]
            lost = {tuple(a): h for a, h in rep["exceptions"] if h >= 0}
            for gone in combinations(range(26), 4):
                kept = [v for i, v in enumerate(full) if i not in gone]
                rank = fox.x.old.f.rank(kept, 1000003)
                self.assertEqual(rank, 21 - (gone in lost))
                if gone in lost:
                    ray = r["rays"][lost[gone]][0]
                    self.assertTrue(any(ray))
                    self.assertTrue(
                        all(not sum(x * y for x, y in zip(row, ray)) for row in kept)
                    )
        # Independently solve the change of basis over the rationals,
        # then evaluate the quadratic on its dual rows and their sums.
        planes = [v["plane"] for v in fox.get("fox", fox.XXV)["planes"]]
        for i, j in combinations(range(3), 2):
            A = [
                [Fraction(x) for x in row] + [Fraction(k == m) for m in range(6)]
                for k, row in enumerate(zip(*(planes[i] + planes[j])))
            ]
            for k in range(6):
                b = next(h for h in range(k, 6) if A[h][k])
                A[k], A[b] = A[b], A[k]
                A[k] = [v / A[k][k] for v in A[k]]
                for h in range(6):
                    if h != k:
                        A[h] = [x - A[h][k] * y for x, y in zip(A[h], A[k])]
            for off, plane in ((0, planes[i]), (3, planes[j])):
                B = [v[6:] for v in A[off : off + 3]]
                for q, proof in r["rays"]:

                    def value(x):
                        return sum(
                            c * x[a - 1] * x[b - 1]
                            for c, (a, b) in zip(q, fox.x.f.MONOMIALS)
                        )

                    S = [
                        [
                            value([a + b for a, b in zip(u, v)]) - value(u) - value(v)
                            for u in B
                        ]
                        for v in B
                    ]
                    det = sum(
                        (-1) ** sum(a > b for a, b in combinations(t, 2))
                        * prod(S[k][v] for k, v in enumerate(t))
                        for t in permutations(range(3))
                    )
                    if det or any(
                        S[a][a] * S[b][b] > S[a][b] ** 2
                        for a, b in combinations(range(3), 2)
                    ):
                        continue
                    self.assertEqual([a for a, x in enumerate(q) if x], [18])
                    physical = [
                        sum(x * y[4] for x, y in zip(t, B)) for t in zip(*plane)
                    ]
                    self.assertLess(min(physical), 0)
                    self.assertGreater(max(physical), 0)

    def test_support_prices(self):
        front = {0: 0}
        for key, row in data("transport"):
            nxt = {}
            for k, c in front.items():
                for h, v, *_ in row["front"]:
                    nxt[k + h] = min(c + v, nxt.get(k + h, 10**6))
            front = nxt
        self.assertEqual((min(front), front[53]), (53, 348))
        self.assertEqual(min((v, k) for k, v in front.items()), (269, 66))
        self.assertEqual(
            [x[:4] for x in data("fold")],
            [
                [2, 308, 308, 310],
                [4, 314, 315, 316],
                [128, 313, 315, 315],
                [256, 308, 308, 310],
            ],
        )
        self.assertEqual(
            [q[0] for q in data("disclosure")["codes"]], [2] * 4 + [3] * 4 + [4] * 4
        )
        self.assertEqual([x[1] for x in data("disclosure")["faces"]], [7, 7])
        self.assertEqual(
            [r[2] for r in data("disclosure")["dispatch"][-2:]], [316, 316]
        )
        self.assertEqual(
            [v[-1] for v in data("knots")["words"] if v[-1] is not None], [16]
        )
        self.assertEqual(len(data("angles")["clauses"]), 73)

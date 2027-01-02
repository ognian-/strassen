"""Archived physical checks independent of the LXVI pricing searches."""

import json
import unittest
from itertools import combinations
from pathlib import Path


def read(name, year=66):
    return json.loads(
        (
            Path(__file__).parent / "artifacts" / f"campaign{year}" / (name + ".json")
        ).read_text()
    )


class TestPrices(unittest.TestCase):
    def test_booking(self):
        D = read("rightsets_rounds")["dates"]
        self.assertEqual(D["fees"], 496)
        self.assertEqual(sum(n for (k, h), n in D["counts"] if h), 576)
        self.assertEqual(sum(n for (k, h), n in D["counts"]), 1 << 14)
        self.assertEqual(len(D["paths"]), 83)
        for t in D["schedules"]:
            self.assertEqual(len(t), 7)
            for i, j, m, e, W in D["paths"]:
                if not i:
                    self.assertGreaterEqual(sum(m >> k & 1 for k in t), 2)
        for start, r, P in D["orders"]:
            self.assertEqual(len(P), 3 if not start else 28)
            for a, b in P:
                u, v = r.index(a) + start + 1, r.index(b) + start + 1
                self.assertEqual((u % 3, v % 3), (1, 0))
                self.assertGreaterEqual(v + 1, u)

    def test_cards(self):
        D = read("rightsets_rounds")["cards"]
        self.assertEqual(
            D["retraction"],
            {
                k: v
                for k, v in read("rightsets_lock", 65).items()
                if k in D["retraction"]
            },
        )
        for m, j, i, changes, costs in D["cases"]:
            self.assertEqual(
                sum(n <= 2 * m - 1 for n in costs), 1 + int(j == 3 and m == 1)
            )
            self.assertEqual(len(changes), len(costs))

    def test_warm(self):
        D = read("rightsets_warm")
        self.assertEqual(
            [sorted(x[0] for x in r) for r in D["trees"]],
            [[264, 272], [264, 272], [264, 265, 272, 393]],
        )
        for i, row in enumerate(D["trees"]):
            for m, W in row:
                if i < 2:
                    self.assertEqual(W[0], 355)
                if i == 0:
                    self.assertEqual(W[1], 2)
                self.assertTrue(m & 256)
                self.assertIn(m, W)

    def test_frontiers(self):
        D = read("rightsets_routes")
        for p, R in D:
            self.assertEqual(
                set(map(tuple, R[2]["native"])),
                set(map(tuple, R[0]["native"])) & set(map(tuple, R[1]["native"])),
            )
            for t in R:
                for n, e, g, W in t["front"]:
                    self.assertEqual(n, len({(tuple(u), tuple(v)) for u, v in W}))
                    self.assertEqual(g, sum(len(u) == 3 for u, v in W))
                    self.assertEqual(
                        n - e,
                        sum(len(u) == 2 and [*u, v[1]] in t["native"] for u, v in W),
                    )
                for a, b in zip(t["front"], t["front"][1:]):
                    self.assertEqual((b[0] - a[0], b[1] - a[1]), (1, -1))

    def test_exits(self):
        for r in read("rightsets_128"):
            self.assertEqual(r["consistent"], len(r["lists"]))
            self.assertEqual(r["open"], sum(q[-2] < 0 for q in r["lists"]))
            for q in r["lists"]:
                self.assertEqual(q[0].bit_count() + r["drop"], 81)
                if q[-3]:
                    self.assertEqual(q[-2], 0)


class TestLifts(unittest.TestCase):
    def test_six(self):
        A = read("issued")
        C = read("issued_code")
        self.assertEqual(len(A["swaps"]), 180)
        self.assertTrue(all(row[-1] for row in A["swaps"]))
        self.assertEqual(len(A["data"]), 105)
        for a, b, n, V, T, P in A["data"]:
            self.assertEqual(len(V), 6)
            for i in range(6):
                self.assertTrue(any(m >> i & 1 for m in P))
            for s in C["groups"]["cover"]:
                self.assertTrue(any(m & s == s for m, _ in T))
            if n == 16:
                self.assertEqual(len(set(V)), len(P))
                for m, j in T:
                    self.assertTrue(all(V[x] == V[j] for x in range(6) if m >> x & 1))
        self.assertEqual(
            min((a ^ b).bit_count() for a, b in combinations(C["warnings"], 2)), 3
        )

    def test_cards_and_masks(self):
        D = read("fresh")
        for tag in ("extra", "minimum"):
            a = D[tag]
            self.assertEqual(sum(a["hist"]), a["pass_all"])
            t = a["winner"]
            self.assertEqual(
                t["distinct"], max(i for i, v in enumerate(a["hist"]) if v)
            )
            self.assertEqual(len(set(t["words"])), 78)
            self.assertTrue(t["pairs"])
            self.assertTrue(
                all(t["columns"][i] == t["columns"][j] for i, j in t["pairs"])
            )
        self.assertEqual(D["minimum"]["winner"]["t_weight"], 9)
        self.assertEqual(D["reverse"], [127])

    def test_signed(self):
        D = read("cuts")
        self.assertEqual(len(D["three"]), 4)
        self.assertEqual(len(D["signed"]), 35)
        for s, n, a, b in D["signed"]:
            self.assertEqual(n, (910 - len(s)) * (909 - len(s)) // 2)
            self.assertEqual(a + b, 0)
        self.assertEqual(sum(v["counts"]["trials"] for v in D["three"]), 224)
        self.assertTrue(
            all(not v["passes"] and not v["counts"]["79_remaining"] for v in D["three"])
        )

    def test_tickets(self):
        D = read("rightsets_rounds")
        for L, m, exact, cap in D["quotes"]["tab"]:
            self.assertEqual(exact, cap)
            self.assertEqual(exact, 2 * m if L == 3 else max(2, 3 * m - 2))
        A = D["rounds"]
        G = A["gaps"]
        self.assertEqual(G[0][0][:2], [[2, 1, True, True], 8])
        self.assertEqual(G[1][0][:2], [[2, 3, True, True], 2])
        for shape, n, (L, common, full, gap) in G[0]:
            self.assertEqual(len(L), len(set(L)))
            self.assertEqual(
                len({tuple(e) for j in L for e in A["rounds"][j]}), 12 - shape[1]
            )
            self.assertTrue(all(q > 0 for q in gap))

    def test_donors(self):
        D = read("issued_code")["all"]
        self.assertEqual(D["n"], 2992)
        self.assertEqual(D["overlap"], [[1, 4]])
        self.assertFalse(any(D["other"]) or D["pairs"])
        # Five mutually restricted centers use 15 out of 16 vertices.
        B = [{j for j in range(16) if (i ^ j).bit_count() <= 1} for i in range(16)]
        count = 0
        for L in combinations(range(16), 5):
            links = [(i, j) for i, j in combinations(L, 2) if B[i] & B[j]]
            if all(sum(i in a for a in links) == 2 for i in L):
                self.assertEqual(len(set.union(*(B[i] for i in L))), 15)
                count += 1
        self.assertGreater(count, 0)

    def test_second_faces(self):
        D = read("rightsets_128")
        for M, T in zip(D, read("rightsets_finish"), strict=True):
            self.assertEqual([w[0] for w in M["lists"] if w[-2] < 0], [w[0] for w in T])
            self.assertTrue(all(w[-2] == 0 for w in T))
            for w in T:
                self.assertIn(w[-2], [-1, 0])

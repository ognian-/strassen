"""Independent finite controls for LVIII. Read the actual archived populations."""

import json
from fractions import Fraction
from itertools import combinations
from math import gcd, isqrt, log
from pathlib import Path
from unittest import TestCase

import numpy as np
from sympy import Matrix

from composition.fiftyeight import _horizons_freq as ff
from composition.fiftyeight import _horizons_rights as rr
from composition.fiftyeight import _horizons_ring as hr
from composition.fiftyeight import _horizons_waves as ww
from composition.fiftyseven.horizons_geometry import BASE

FILE = Path(__file__).parent / "artifacts" / "campaign58"
A = json.loads((FILE / "horizons_integer.json").read_text())
B = json.loads((FILE / "horizons.json").read_text())


class IntegerTests(TestCase):
    def test_sums(self):
        for v in (121, 997, 2701):
            p, L = ww.population(2, v)
            expect = [
                k for k in range(2, v + 1) if all(k % j for j in range(2, isqrt(k) + 1))
            ]
            self.assertEqual((np.flatnonzero(p) + 2).tolist(), expect)
            value = 0.0
            for k in expect:
                h = k
                while h <= v:
                    value += log(k)
                    h *= k
            n, q = ww.previous(v)
            self.assertEqual(n, len(expect))
            self.assertAlmostEqual(q, value, 8)
            self.assertAlmostEqual(L.sum(), value, 8)

    def test_hits(self):
        for a in ("7872", "8772"):
            record = A["bands"][a]["witnesses"]
            r = int(a) + 3
            self.assertTrue(record[str(r)]["dims"][1])
            self.assertTrue(record[str(r)]["energy"][1][0] > 100)
            self.assertEqual(record[str(r - 2)]["dims"], [0, 0])
            self.assertEqual(record[str(r + 2)]["dims"], [0, 0])
            for t, u in record[str(r)]["pairs"]:
                x, y = sorted((t, u - 1))
                self.assertEqual(x * (r + y), -r * (r - y))

    def test_minor_and_alias(self):
        from composition.fiftyseven import commonlist

        lists = json.loads((BASE / "commonlist.json").read_text())
        I = [v - 1 for v in lists["joint"]["list"] + [1, 9]]
        U, V = commonlist.matrices()
        self.assertTrue(np.allclose(U[:, 5], V[:, 1]))
        self.assertEqual(np.linalg.matrix_rank(np.column_stack([U, V])), 18)
        for X in (U, V):
            for h in combinations(I, 14):
                self.assertEqual(np.linalg.matrix_rank(X[list(h)]), 14)
        mask = ff.integers(np.arange(8) * 8 + [0, 0, 0, 0, 2, 0, 0, 0])
        self.assertFalse((mask[:, 3] - mask[:, 7]).any())

    def test_extras(self):
        D = A["slopes"]["two"]
        opts = D["options"]
        v = sum(1 << opts.index(x) for x in D["extra"])
        self.assertTrue(all(v & c for c in D["clauses"]))
        self.assertEqual(len(D["extra"]), 5)
        Z = A["slopes"]["responses"]
        self.assertEqual(
            [int(j) for j, (a, b) in Z.items() if abs(a) == gcd(b, 21) == 1],
            [69, 79, 109],
        )
        for p, q, r in A["slopes"]["margins"].values():
            self.assertGreaterEqual(min(q, r), 0)
        # For a selection of two old losses verify the augmented lattice directly.
        from sympy.matrices.normalforms import hermite_normal_form

        from composition.fiftyseven._annular import table
        from composition.fiftyseven.slopebasis import SITES

        rows, _ = table()
        for d in [(102, 92), (40, 82), (59, 105)]:
            U = Matrix([rows[j] for j in SITES + D["extra"] if j not in d])
            self.assertEqual(hermite_normal_form(U.T), Matrix.eye(22))


class HorizonTests(TestCase):
    def test_issue(self):
        # Capacity counts by occupancy without retaining a schedule.
        raw, sig, active, arrivals = rr.pur.alphabets()
        for i, record in enumerate(B["triples"]["panel"]["extra"]):
            floor, _, first, key, replies = record
            self.assertEqual(floor, 1)
            self.assertEqual(first, [29, 27, 44, 42, 42, 44][i])
            previous = [rr.RAW[i], *rr.RAW, first]
            tests = [(first, key), *((r, x) for _, r, x in replies)]
            for h, (r, (o, m, s)) in zip(previous, tests, strict=True):
                self.assertIn((s, m), arrivals)
                self.assertEqual(sig[r], o)
                self.assertLessEqual(len(rr.pur.swaps(raw[h], raw[r])), 1)
        groups = (
            [(1,), (5, 13, 15), (5, 13, 15), (11, 21), (17,), (24,)],
            [(7,), (11,), (19,), (24,), (24,), (25, 26)],
            [(17,), (18,), (19, 24), (20,), (20,), (26,)],
        )
        bills = []
        for g in groups:
            row = {(0,) * 6: 0}
            for v in active + active:
                z = [
                    min(
                        len(rr.pur.swaps(v, w))
                        for w, o in zip(raw, sig, strict=True)
                        if o in t
                    )
                    for t in g
                ]
                nxt = {}
                for k, fee in row.items():
                    for j, c in enumerate(z):
                        if k[j] == 3:
                            continue
                        key = k[:j] + (k[j] + 1,) + k[j + 1 :]
                        nxt[key] = min(nxt.get(key, 10000), fee + c)
                row = nxt
            bills.append(row[(3,) * 6])
        self.assertEqual(min(bills), B["triples"]["open"][0][-1])
        self.assertGreaterEqual(min(bills[::2]), 47)
        self.assertEqual(B["triples"]["issue"][0][-1], 47)
        self.assertTrue(all(v[2] == 2 for v in B["splits"].values()))

    def test_attachment(self):
        sizes = []
        for value in range(16):
            change = [
                s
                for s in (1, 2, 3)
                if any((value >> i ^ value >> (i ^ s)) & 1 for i in range(4))
            ]
            sizes.append(len(change))
        self.assertEqual([sizes.count(i) for i in range(4)], [2, 0, 6, 8])
        # Truth tables for the action outputs at h=2 on two different branch rules.
        from itertools import product

        # State bits are x, y and the observed D. The decision is D + F(x,y).
        columns = (1, 2, 3, 4)
        for f, goal in ((6, 16), (8, 17)):
            bills = []
            for counts in product(range(3), repeat=4):
                if all(
                    sum(
                        c
                        for v, c in zip(columns, counts, strict=True)
                        if ((x ^ y) & v).bit_count() % 2
                    )
                    >= 2
                    for x, y in combinations(range(8), 2)
                    if ((x ^ y) >> 2 ^ (f >> (x & 3)) ^ (f >> (y & 3))) & 1
                ):
                    bills.append(
                        sum(c * p for c, p in zip(counts, (2, 3, 4, 4), strict=True))
                    )
            self.assertEqual(min(bills), goal)

    def test_flags(self):
        r = json.loads((BASE / "horizons.json").read_text())["rank"]
        self.assertEqual(
            Fraction(r["classes"][r["best"][1]]["fee"]), Fraction(10289, 187489)
        )
        for key in ("five", "relaxed"):
            self.assertEqual(min(t[2] for t in B["flags"][key]), 0)

    def test_integral_obstruction(self):
        # Independent rows from the older archives. Check the three individual
        # local prices and the common exterior parity before forming any HNF.
        from composition.fiftysix import hubprice as hb

        old = json.loads((BASE.parent / "campaign54/opposite.json").read_text())
        raw = old["second"]["raw"] + [
            json.loads((BASE.parent / "campaign53/tradeoff.json").read_text())[
                "observations"
            ]["raw"][1]
        ]
        costs = []
        exteriors = []
        for probe in (6, 12, 21):
            self.assertIn(probe, B["pivots"]["1"]["probes"])
            g, h = divmod(probe, 9)
            price = raw[h]
            costs.append(hb.tradeoff.core(hb.TESTS[h], [4 * g + (1 ^ g)]))
            exteriors.append(
                [
                    price[sum(1 << (i ^ g) for i in range(4) if j >> i & 1) - 1]
                    for j in range(1, 16)
                ]
                + [price[15]]
                + [price[16 + (i ^ g)] for i in range(4)]
            )
        self.assertEqual(costs, [4, 15, 16])
        self.assertTrue(all(sum(row) % 2 == 0 for row in zip(*exteriors, strict=True)))
        self.assertEqual(
            [B["pivots"][str(t)]["ledger"][-1] for t in (0, 1, 3)], [True, False, True]
        )

    def test_time(self):
        q = B["paths"]
        self.assertEqual((len(q["one"]), len(q["two"])), (5, 4))
        for t in ("one", "two"):
            self.assertEqual(q[t][-1], [3, 3, 3, 0])
        self.assertEqual(B["calendar"]["1324/1/1"][2][3], [32, 31, 30])
        self.assertEqual(
            sum(v[2][3][0] > v[2][3][2] for v in B["calendar"].values()), 33
        )
        self.assertEqual(len(B["calendar"]), 96)
        self.assertEqual(B["advice"]["common"]["price"], 3)
        self.assertEqual(len(B["advice"]["reached"][1]), 3)

    def test_recipes(self):
        for d, a, b, c in B["guards"]["prices"]:
            self.assertGreaterEqual(c, d + a + b + min(a, b))
        # Two independent arithmetic checks for the binary-mask representation of ternary rows.
        for n in (3, 5, 7):
            t = range(1 << n)
            rows = [[(v >> i) & 1 for i in range(n)] for v in t]
            self.assertEqual(rr.trank(t), n)
            self.assertEqual(rr.trank([3, 5, 6]), 3)
            self.assertEqual(len(rows), 1 << n)
        self.assertIn([5, 2, 10, 9, 7], B["niven"])
        self.assertEqual(B["guards"]["small"], [8, 8])
        self.assertEqual(sum(q[-1] for q in B["slope"]["histogram"]), 240)

    def test_primitive(self):
        Z = B["intersection"]["orbits"]
        I, K = hr.basis(4)
        for mask, t in [(127, [12, 4]), (223, [30, 10])]:
            row = next(q for q in Z if q[0] == mask)
            self.assertEqual(row[3:5], t)
            v = np.array(row[6])
            self.assertEqual(gcd(*v.tolist(), t[1]), 1)
            for x in (v, K[:, row[5]].sum(1)):
                e = dict(zip(I, x, strict=True))
                e.update({k ^ 255: w for k, w in zip(I, x, strict=True)})
                for T in combinations(range(8), 3):
                    self.assertEqual(
                        sum(a for k, a in e.items() if all((k >> i) & 1 for i in T)), 0
                    )

    def test_saturated_exchanges(self):
        # A structured witness after 500 unproductive greedy orders. Verify
        # all replacement prices by an integer rank-one inverse update.
        _, K = hr.basis(4)
        I = [0, 1, 2, 3, 5, 6, 7, 9, 15, 16, 21, 23, 27, 29]
        self.assertEqual(abs(Matrix(K[I]).det()), 2)
        R = np.array(2 * Matrix(K) * Matrix(K[I]).inv(), dtype=int)
        self.assertTrue(np.array_equal(R @ K[I], 2 * K))
        self.assertEqual((np.abs(R[:, 0]).max(), np.abs(R[:, 0]).sum()), (3, 30))
        self.assertEqual(np.abs(R).sum(), 298)
        self.assertEqual(np.abs(R).sum(0).max(), 30)
        self.assertTrue((np.abs(R[[10, 11]]) == 1).all())
        self.assertEqual((np.abs(R) == 1).all(1).sum(), 15)
        costs = []
        for t, k in zip(*np.where(np.abs(R) == 1), strict=True):
            s = R[t, k]
            V = (R - s * np.outer(R[:, k], R[t])) // 2
            V[:, k] = s * R[:, k]
            J = I.copy()
            J[k] = t
            self.assertTrue(np.array_equal(V @ K[J], K))
            A = np.abs(V)
            costs.append((A.max(), A.sum(), A.sum(0).max(), t, I[k]))
        self.assertEqual(len(costs), 223)
        self.assertEqual(min(costs), (2, 140, 18, 20, 27))

    def test_clocks(self):
        U, V = B["compass"]["rows"]
        x, y = B["compass"]["counts"]
        self.assertEqual(x * Fraction(U[2]) + y * Fraction(V[2]), 0)
        self.assertNotEqual(x * Fraction(U[3]) + y * Fraction(V[3]), 0)
        for row in B["irregular"]:
            self.assertLessEqual(sum(map(abs, row[2])), 16)
        self.assertEqual(B["cut"]["marked"], [28, 6])
        self.assertTrue(all(j[3] in [7, 10, 18] for j in B["jordan"]))

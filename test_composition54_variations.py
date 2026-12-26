"""Independent erasure, rank and communication checks on the two row systems."""

from itertools import combinations, pairwise
from unittest import TestCase

from sympy import Matrix

from composition.fiftyfour.common import old, past
from composition.fiftytwo.banks import bits, family


def legal(q, b, masks):
    return all((b & m).bit_count() >= q for m in masks)


def choices(q, b, masks):
    tight = [m for m in masks if (m & b).bit_count() == q]
    return {
        i: sum(
            1 << j
            for j in range(66)
            if (j == i or not b >> j & 1) and legal(q, (b ^ (1 << i)) | (1 << j), tight)
        )
        for i in bits(b)
    }


class Repurchase(TestCase):
    def test_bill(self):
        D = past(54, "returnbanks")
        R = past(54, "returnflats")
        self.assertEqual(D["cheap_four"][0], 381024)
        self.assertEqual(sum(v for i, v in D["cheap_four"][1]), 381024)
        self.assertEqual(len(D["narrow"]), 8)
        self.assertEqual([x[-1] for x in R["audit"]["ranks"]], [3993893, 189905])
        self.assertEqual((R["audit"]["one"], R["audit"]["pairs"]), (264, 38))
        self.assertEqual([(v[0], len(v[2])) for v in R["small"]], [(1, 4), (2, 2)])
        P, _, _ = family()
        for f, tariff in enumerate(
            (
                [30248, 33631, 40370, 50988, 64433, 78152, 88537, 99387],
                [30248, 33635, 40610, 50992, 64435, 78155, 88538, None],
            )
        ):
            self.assertEqual([t[f]["best"] for t in R["front"]], tariff)
            for q, v in enumerate(R["front"], 1):
                for B in v[f]["ties"]:
                    self.assertTrue(legal(q, B, R["catalogue"]))
                    U = choices(q, B, R["catalogue"])
                    bill = sum(P[x] for x in U) + max(
                        min(P[y] for y in bits(t) if not f or y != x)
                        for x, t in U.items()
                    )
                    self.assertEqual(bill, tariff[q - 1])

    def test_minimum_menu(self):
        R = past(54, "returnflats")
        W = past(54, "returnmenus")
        U = R["catalogue"]
        self.assertEqual([a[2] for a in W["all"]], [34, 17, 15])
        self.assertEqual([len(W["minimal"]), len(W["forced"])], [24, 31])
        self.assertEqual(len(W["disjoint"]), 34)
        for k, r, w, t in W["normals"]:
            A = old("normals")["systems"][r]
            self.assertEqual(t, U[k])
            self.assertEqual(
                t,
                sum(
                    1 << i
                    for i, v in enumerate(A)
                    if sum(a * b for a, b in zip(w, v, strict=True))
                ),
            )
        seen = set()
        for (q, B, x, y), M in W["disjoint"]:
            N = B ^ (1 << x)
            if y >= 0:
                N |= 1 << y
            self.assertEqual(M, [k for k, m in enumerate(U) if (m & N).bit_count() < q])
            self.assertTrue(M and not seen.intersection(M))
            seen.update(M)
        selected = [U[i] for i in W["minimal"][0]]
        for q, (a, b) in enumerate(R["front"], 1):
            for B in set(a["ties"]) | set(b["ties"]):
                self.assertEqual(choices(q, B, selected), choices(q, B, U))

    def test_weighted(self):
        P, _, _ = family()
        R = past(54, "returnflats")
        D = past(54, "nestcost")
        self.assertEqual(len(D["orders"]), 111)
        self.assertEqual((D["tests"], D["feasible"]), (4368, 1222))
        for q, B, order, examples in D["orders"]:
            self.assertEqual(sorted(order), list(bits(B)))
            U = choices(q, B, R["catalogue"])
            V = dict(U)
            for x in order:
                S = sorted(
                    ({j for j, m in V.items() if m >> k & 1} for k in bits(V[x])),
                    key=len,
                )
                self.assertTrue(all(a <= b for a, b in pairwise(S)))
                del V[x]
            for f, t, D, (bill, M, dual) in examples:
                Z = {
                    i: {j for j in bits(m) if P[j] <= t and (not f or j != i)}
                    for i, m in U.items()
                }
                self.assertTrue(all(Z[i].intersection(M) for i in Z))
                self.assertTrue(all(not Z[i] & Z[j] for i, j in combinations(D, 2)))
                self.assertEqual(sum(P[i] for i in M), bill)
                self.assertEqual(sum(c for x, c in dual), bill)
                for j, p in enumerate(P):
                    self.assertLessEqual(sum(c for x, c in dual if j in Z[x]), p)

    def test_triple(self):
        z = past(54, "nestbreak")
        B = 81983
        self.assertEqual(z["first"], [[30257, B]])
        self.assertEqual(z["capped"], [[30267, B]])
        rows, labels = z["triple"]
        for i, x in enumerate(rows):
            for j, y in enumerate(labels):
                ids = list(bits((B ^ (1 << x)) | (1 << y)))
                valid = all(
                    Matrix([A[k] for k in ids]).det() != 0
                    for A in old("normals")["systems"]
                )
                self.assertEqual(valid, i != j)
        U = dict(z["table"])
        self.assertFalse(U[0] & U[2] & U[4])

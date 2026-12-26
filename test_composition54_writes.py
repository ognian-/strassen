"""Independent checks for the price of separating products and the common split threshold."""

from fractions import Fraction as F
from itertools import product
from unittest import TestCase

import numpy as np

from composition.fiftyfour._paired import canonical, groups
from composition.fiftyfour._writecost import (
    bases,
    costs,
    junction,
    placement,
    terminal,
    word,
)
from composition.fiftyfour.common import past
from composition.fiftyfour.fourwrites import act_binary
from composition.fiftyfour.splitratio import edges
from composition.fiftythree.rigidboxes import evaluation


class TestWrites(TestCase):
    def test_addressed(self):
        D = past(54, "writecensus")
        for C, out in past(54, "rawpairs").items():
            S = D[C if C != "11" else "00"]
            self.assertEqual(out["size"], 2 * S["size"])
            for name, L in out["prices"].items():
                if name.startswith("addressed"):
                    continue
                self.assertEqual([[i, 2 * t] for i, t in S["prices"][name]], L)
        R = past(54, "rawpairs")["11"]
        self.assertEqual(set(R["example"].values()), {6})
        self.assertEqual(R["prices"]["addressed_extra"][-1], [64, 729])

    def test_indivisible(self):
        # Direct all two-pair states, no branch pruning or marginal relaxation.
        for r in past(54, "splitratio")["cases"][:4]:
            c = tuple(map(int, r["corners"]))
            top = F(0)
            for x, a, y, P, U, V in edges(c):
                for p in product(*(range(len(t)) for t in P)):
                    A = sum(t[i] for t, i in zip(U, p, strict=True))
                    B = sum(t[i] for t, i in zip(V, p, strict=True))
                    q = sum(int(t[i]) for t, i in zip(P, p, strict=True))
                    top = max(top, F(int(A.min() - B.min()), q))
            self.assertEqual(top, F(r["rate"]))

    def test_replication(self):
        S = past(54, "splitduals")
        D = past(54, "splitmultiples")
        self.assertEqual(
            [r["period"] for r in D["cases"]], [2, 1, 1, 1, 51768, 30, 30, 18, 1]
        )
        for r, t in zip(S["cases"], D["cases"], strict=True):
            if not r["dual"]:
                continue
            c = tuple(map(int, r["corners"]))
            L = r["dual"]
            x, a, k = L["edge"]
            y = int(junction(len(c))[1][x, a])
            P = costs(c)
            z = placement(c)
            A, B = [terminal(P, z, q) for q in (x, y)]
            fee = 0
            initial = np.zeros(len(z), int)
            final = np.zeros(len(z), int)
            for i, (_, C) in enumerate(P.values()):
                row = L["groups"][i]
                self.assertEqual(sum(m for j, m in row), t["period"])
                for j, m in row:
                    initial += m * A[i][j]
                    final += m * B[i][j]
                    fee += int(m * C[x, a, j])
            self.assertEqual(final[k], min(final))
            self.assertEqual(F(int(min(initial) - min(final)), fee), F(r["rate"]))
            self.assertTrue(
                all(v["minor"] and v["period"] == L["multiplicity"] for v in t["tight"])
            )

    def test_counts(self):
        T = past(54, "writecensus")["000"]
        self.assertEqual(T["size"], 28**7)
        self.assertEqual(T["prices"]["enhanced-subset"], [[0, 28**7 - 24], [1, 24]])
        self.assertEqual(T["top"]["physical_first-physical"][0], 58)
        self.assertEqual(T["top"]["physical-relaxed"][0], 30)
        D = past(54, "splitmixtures")["cases"][4]
        self.assertEqual(D["all"], [["3/10", "7/22"]])
        self.assertEqual(len(D["changes"]), 1008)
        self.assertEqual(len(past(54, "onerow")["exceptions"]), 24)

    def verify(self, c, F, r):
        h = len(c)
        goal = evaluation(canonical(c))
        total = 0
        steps = r.get("path", r.get("steps"))
        for t, i, j, n in steps:
            before = np.array([np.concatenate(b) for b in F])
            if t == 0:
                self.assertEqual(F[i][0].tolist(), F[j][0].tolist())
                F[i][2][:] ^= F[j][2]
                F[j][1][:] ^= F[i][1]
            else:
                for s, b, w in F:
                    if t != 1 and (t == 2) != bool(s.all()):
                        continue
                    w[h + i :: 2 * h] ^= w[h + j :: 2 * h]
                    b[h + j :: 2 * h] ^= b[h + i :: 2 * h]
            self.assertTrue(np.array_equal(evaluation(F) % 2, goal))
            total += n
            self.assertEqual(
                np.count_nonzero(before != np.array([np.concatenate(b) for b in F])), n
            )
        self.assertEqual(total, r["cost"])

    def test_rare(self):
        A = past(54, "writeroutes")["rare"]
        for x, p, r in A:
            self.verify((0, 0, 0), word((0, 0, 0), x, p), r)

    def test_four(self):
        R = past(54, "fourwrites")
        self.assertEqual(R["static"]["cost"], 125)
        self.assertEqual(min(R["first"]), 123)
        self.assertEqual(len(R["second"]), 144)
        self.assertEqual(min(row[-1] for row in R["second"]), 124)
        self.assertEqual(past(54, "squareprices")["rate"], "3/5")
        x, p = R["source"]
        _, T, V = bases(4)
        c = (0,) * 4
        for r in (R["static"], R["minimum"]):
            P = act_binary(canonical(c), T[x].T, V[x].T)
            A = []
            for g, j in zip(groups(P).values(), p, strict=True):
                for k in range(len(g)):
                    W = sum(T[j][i, k] * P[z][2] for i, z in enumerate(g)) % 2
                    B = sum(V[j][k, i] * P[z][1] for i, z in enumerate(g)) % 2
                    A.append((g[k], (P[g[k]][0], B, W)))
            self.verify(c, [v for i, v in sorted(A)], r)

"""Independent checks for the integer lift classification and coefficient certificates."""

from unittest import TestCase

import numpy as np

from composition.fiftyfour._heights import expand
from composition.fiftyfour._paired import canonical, check, factors, groups, sampled
from composition.fiftyfour.common import past
from composition.fiftyfour.cuberoutes import resolve
from composition.fiftyfour.heightaudit import obstruction, replay
from composition.fiftyfour.palettes import colors, label_data, palette, realize
from composition.fiftyfour.splittings import extract, matrices, number
from composition.fiftythree.rigidboxes import evaluation


def full_minor(M):
    for i in range(len(M)):
        j = i + np.flatnonzero(M[i:, i])[0]
        M[[i, j]] = M[[j, i]]
        rows = np.flatnonzero(M[i + 1 :, i]) + i + 1
        M[rows] ^= M[i]
    return np.all(M.diagonal())


class Integral(TestCase):
    def test_minors(self):
        for row in past(54, "tangent")["blocks"]:
            v, u = row["corners"]
            V, U = canonical((v,)), canonical((u,))
            e = np.eye(4, dtype=int)

            def col(a, w, b):
                return np.outer(np.outer(a, w), b).ravel()

            C = [col(a, w, x) for a, b, w in V for x in e]
            C.extend(col(a, x, b) for a, b, w in U for x in e)
            for s in row["shared"]:
                w, b = V[groups(V)[s][0]][2], U[groups(U)[s][0]][1]
                C.extend(col(x, w, b) for x in e)
            A = np.column_stack(C) % 2

            def indices(t):
                return [i for i in range(90) if int(t, 16) >> i & 1]

            for k, rank in zip(("minor", "fixed"), row["ranks"]):
                I, J = map(indices, row[k])
                self.assertEqual((len(I), len(J)), (rank, rank))
                self.assertTrue(full_minor(A[np.ix_(I, J)]))
            for z in row["generators"]:
                self.assertFalse((A[:, indices(z)].sum(axis=1) % 2).any())

    def test_images(self):
        D = past(54, "productcounts")
        self.assertEqual(D["one_pair"], 512)
        self.assertEqual([x["matrices"] for x in D["two"]], [640, 256, 256, 256])
        self.assertEqual(number((2,), 3), 18944)
        self.assertEqual([x[-1] for x in D["two"][0]["counts"]], [594, 108, 27])
        for z in past(54, "splittings")["demos"]:
            F = [tuple(map(np.array, t)) for t in z["product"]]
            c = z["corners"]
            check(c, F)
            X, Y, P, Q = extract(matrices(F), len(c))
            I = np.eye(len(c), dtype=int)
            self.assertTrue(np.array_equal(P @ Q, Q @ P))
            for A, B in ((X, Y), (P, P), (Q, Q)):
                self.assertTrue(np.array_equal(A @ B, I))
            for A in (P, Q):
                self.assertTrue(np.array_equal(A % 2, I))

    def test_permutations(self):
        for c, F, *_ in sampled(3):
            if c not in ((0, 1, 1), (3, 2, 1)):
                continue
            F = F[::2] + F[1::2]
            data = label_data(c, F)
            out = set()
            for x in colors(len(c), data[-1]):
                G = realize(c, F, data, *palette(c, data, x))
                out.add(tuple(tuple(s) for s, b, w in G))
            self.assertEqual(len(out), 2 ** sum(map(len, data[-1])))

    def test_audit(self):
        S = past(54, "signheight")["records"]
        H = past(54, "heightpaths")["records"]
        self.assertEqual(sum("cells" in s for s in S), 23)
        B = past(54, "heightaudit")
        self.assertEqual(B["updates"], 5112)
        for i, (c, G, X, Y) in enumerate(sampled()):
            if "cells" in S[i]:
                obstruction(G, S[i]["cells"])
            if i in (0, 12, 31, 102, 125, 155, 237, 318, 339):
                F = expand((S[i] | H[i])["list"], len(c))
                check(c, F, G)
                bill = replay(c, F, H[i]["path"], 1 + int("cells" in S[i]))
                self.assertEqual(B["costs"][i], bill)

    def test_cube(self):
        H = past(54, "heights")
        T = past(54, "ternary")
        G = past(54, "framegraphs")
        self.assertEqual(sum(H["totals"]), 28**7)
        self.assertEqual(H["totals"][1:], [160260408, 1621034184])
        self.assertEqual([r[-1] for r in H["by_label"]], [54, 18, 18, 18, 18, 0])
        R = past(54, "cuberoutes")
        m = R["modular"]
        F = expand(m["list"], 3)
        E = expand(m["resolved"]["list"], 3)
        self.assertEqual(factors(F), factors(E))
        gap = evaluation(F) - evaluation(E)
        self.assertFalse((gap % 4).any())
        self.assertEqual(np.count_nonzero(gap), 22)
        for z in (R["forced"], m["resolved"]):
            self.assertEqual(resolve(T, G, z["instance"]), z["compatible"])
            F = expand(z["list"], 3)
            check((0, 0, 0), F)
            self.assertEqual(replay((0, 0, 0), F, z["path"], 1), z["bill"])
        self.assertTrue(all(G["frames"][i][0] > 1 for i in R["forced"]["compatible"]))
        N = R["obstructed"]
        self.assertEqual(resolve(T, G, N["instance"]), [])
        obstruction(expand(N["binary"], 3), N["cells"])

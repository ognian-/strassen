"""Direct separation on the 480 laws and checks on the residual bounds."""

import json
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb, lcm
from unittest import TestCase

import numpy as np

from composition.campaign59 import ARCHIVE
from composition.fiftynine.fanoprobes import EDGES, fans
from composition.fiftynine.multiply import signed


def data(s):
    return json.loads((ARCHIVE / (s + ".json")).read_text())


class TestPrices(TestCase):
    def test_radius(self):
        T = signed().astype(float)
        unique = data("mixed")
        R = data("fanoprobes")
        A, B = unique
        self.assertEqual(
            {int(k): v[0] for k, v in A["first"].items()}, {4: 25, 5: 14, 6: 24, 7: 22}
        )
        self.assertEqual(B["prices"][-1][2:], [480, 56])
        self.assertEqual(R["three"][-1], [9, 25069, 480, 85])
        self.assertEqual(
            Counter(p[0] for p in R["margins"]), {"1": 40, "2/3": 21, "1/3": 24}
        )
        self.assertEqual([x[:2] for x in R["four"]], [[2, 24]])
        rows = R["margins"] + [r[-1] for r in R["four"]]
        for tab in unique:
            for n, b in tab["first"].values():
                rows.extend(b)
        for expected, i, j, Q in rows:
            U = np.array(Q + [[0] * len(Q[0])] * (7 - len(Q))).T
            G = np.zeros((480, 480), dtype=np.int32)
            D = [int(a @ a) * int(b @ b) for a, b in zip(U[::2], U[1::2], strict=True)]
            m = lcm(*D)
            for a, b, d in zip(U[::2], U[1::2], D, strict=True):
                X = np.einsum("i,j,nijk->nk", a, b, T)
                M = (X @ X.T).astype(np.int32)
                t = np.diag(M)
                G = np.maximum(G, (t[:, None] + t - 2 * M) * (m // d))
            np.fill_diagonal(G, 1 << 28)
            self.assertGreater(G.min(), 0)
            self.assertEqual(G.min(), G[i, j])
            self.assertEqual(Fraction(int(G[i, j]), m), Fraction(expected))

    def test_sets(self):
        xs = data("fanoprobes")
        self.assertEqual(
            xs["masks"], [[9, 105], [12, 105], [15, 315], [18, 35], [21, 1]]
        )
        p = xs["prices"]
        for n in range(22):
            self.assertEqual(
                sum(f for a, u, f, g in p["binary"] if a == n), comb(21, n)
            )
        self.assertEqual(
            p["cost"],
            [
                [0, 5, 7, 9, 12, 14, 17, 19, 20, 21],
                [0, 4, 6, 9, 12, 13, 17, 19, 20, 21],
            ],
        )
        T = list(fans())
        self.assertEqual(len(set(T)), 105)
        for n, h, f, w in p["binary"]:
            d = [(s & w).bit_count() for s in T]
            self.assertEqual(min(min(d), n - max(d)), h)
        for i, j in EDGES:
            # Incidence coefficients of both sums in the proof, checked
            # one edge at a time with the rest of the entries zero.
            v = EDGES.index((i, j))
            for z, e in enumerate(EDGES):
                t = len(set(e) & {i, j})
                P = Q = 0
                for m in T:
                    if not (m >> v & 1):
                        Q += m >> z & 1
                        continue
                    if all(
                        sum(1 for g, a in enumerate(EDGES) if k in a and m >> g & 1)
                        == 2
                        for k in (i, j)
                    ):
                        P += m >> z & 1
                self.assertEqual(P, 9 - 6 * t + 18 * (z == v))
                self.assertEqual(Q, 30 - 6 * t - 18 * (z == v))

    def test_small(self):
        T = list(fans())
        q = (1 << 21) - 1
        self.assertEqual(
            sum(
                all((v & m) and (v & (q ^ m)) for m in T)
                for F in combinations(range(21), 5)
                if (v := sum(1 << j for j in F))
            ),
            1680,
        )
        trials = {(a, b): r for a, b, *r in data("fanoprobes")["prices"]["tests"]}
        r = trials[5, 13]
        self.assertEqual(r[2:4], [1, 0])
        self.assertEqual(Counter(r[4:]), {0: 10, 1: 10, 3: 1})
        self.assertEqual(trials[6, 16][1:4], [12775, 0, 0])

"""Independent LX tests of complementary pivots, ternary responses and conic recovery."""

import json
import unittest
from fractions import Fraction as Q
from itertools import combinations, permutations, product
from math import factorial, prod
from pathlib import Path

import numpy as np

from composition.fiftynine.pentagon import Golden
from composition.sixty import batchpivot as bp

ROOT = Path(__file__).parent / "artifacts"
D = json.loads((ROOT / "campaign60/batchdistance.json").read_text())
P = json.loads((ROOT / "campaign60/batchpivot.json").read_text())
R = json.loads((ROOT / "campaign60/batchreturn.json").read_text())


def sign(i, j):
    return (-1) ** ((i & j).bit_count())


def det(A):
    return sum(
        (-1) ** sum(x > y for x, y in combinations(p, 2))
        * prod(row[j] for row, j in zip(A, p))
        for p in permutations(range(len(A)))
    )


def pair(L, M, contrast=False):
    a, b, u, v = L
    c, d, x, y = M
    if contrast:
        u, v, x, y = v, -u, y, -x
    return sum(
        sign(i, j) * l * r for i, l in ((a, u), (b, v)) for j, r in ((c, x), (d, y))
    )


class Ternary(unittest.TestCase):
    def test_splitting(self):
        points = [
            v for v in product(range(3), repeat=4) if next((x for x in v if x), 0) == 1
        ]

        def evalmod(u, v):
            return sum(x * y for x, y in zip(u, v)) % 3

        def full(v):
            return (v[0] * v[3] - v[1] * v[2]) % 3 != 0

        self.assertEqual(len(points), 40)
        for h in points:
            plane = [v for v in points if not evalmod(h, v)]
            rank1 = [v for v in plane if not full(v)]
            self.assertEqual(len(rank1), 4 if full(h) else 7)
            for x in plane:
                if not full(x):
                    continue
                hits = {
                    sum(1 << j for j, v in enumerate(rank1) if evalmod(a, v))
                    for a in points
                    if evalmod(a, x)
                }
                self.assertTrue(any(not i & j for i, j in combinations(hits, 2)))

    def test_rejections(self):
        vals = D["ternary"]
        self.assertEqual(
            [(k, n) for k, n, m in vals["anchor_orbits"]], [(5, 57), (3, 6)]
        )
        for k, _, m in vals["anchor_orbits"]:
            self.assertEqual(
                m, factorial(16) // (factorial(16 - 2 * k) * 2**k * factorial(k))
            )
        self.assertEqual(
            [(t["starts"], t["tests"][-1]) for t in vals["by_scalar_marks"]],
            [(1824, [85096, 8, 0]), (264, [464, 2, 0]), (2, [192, 64, 0])],
        )
        H = np.array([[sign(i, j) for j in range(16)] for i in range(16)])
        C = np.array([[k // (3**i) % 3 for i in range(7)] for k in range(3**7)])
        active = C.sum(axis=1) % 3 == 1
        self.assertEqual(int(active.sum()), 729)
        self.assertEqual(len(vals["only_distance"]), 8)
        for w in vals["only_distance"]:
            B = np.array(
                [
                    [((p >> i) & 1) - ((n >> i) & 1) for i in range(16)]
                    for p, n in w["signed_masks"]
                ]
            )
            self.assertTrue(np.all(abs(B).sum(axis=0) <= 1))
            self.assertTrue(np.all(abs(B).sum(axis=1) >= 2))
            G = (C @ B @ H) % 3
            self.assertGreaterEqual(np.count_nonzero(G[active], axis=1).min(), 7)
            i, j = w["witness"]
            self.assertTrue(active[i] and active[j])
            g, h = G[i], G[j]
            upper = np.count_nonzero(g != h) + 2 * np.count_nonzero((g == h) & (g != 0))
            self.assertEqual(upper, w["bound"])
            self.assertLess(upper, 14)


class Pivot(unittest.TestCase):
    def test_partial(self):
        for k, board in enumerate(D["partial"]):
            A, B = ([(a, b, Q(u), Q(v)) for a, b, u, v in board[n]] for n in ("P", "Q"))
            for slots in [A, B]:
                self.assertEqual(len({x for p in slots for x in p[:2]}), 6)
            self.assertTrue(all(pair(p, q) == 1 for p, q in product(A, B)))
            U = [[pair(p, q, True) for q in B] for p in A]
            self.assertNotEqual(det([r[:2] for r in U[:2]]), 0)
            self.assertEqual(bool(det(U)), bool(k))
            for i, j in product(range(3), repeat=2):
                u, s, t = board["cells"][i][j]
                self.assertEqual(U[i][j], Q(u))
                self.assertEqual(
                    Q(u), Q(s) * prod(p[2] ** 2 - p[3] ** 2 for p in (A[i], B[j]))
                )
                self.assertEqual(t, int(sign(A[i][0] ^ A[i][1], B[j][0] ^ B[j][1]) < 0))
            self.assertEqual(
                sum(r[2] for row in board["cells"] for r in row), 1 if k else 5
            )

    def test_crossings(self):
        self.assertEqual(P["colors"], {"sign": 264, "0": 36, "1": 12})
        # Test all 331 symbolic systems against actual four-by-four minors,
        # evaluating the unscaled Laurent formulas in a separate prime field.
        p = 1009
        inputs = [1, 2, 3, 7]
        reciprocals = [pow(x, -1, p) for x in inputs]

        def sub(q):
            return (
                sum(
                    v * prod(pow(x, n, p) for x, n in zip(inputs[1:], mon))
                    for mon, v in q.items()
                )
                % p
            )

        def old(T, vals):
            return [
                (x, x ^ d, (vals[i] + vals[j]) * 505 % p, (vals[i] - vals[j]) * 505 % p)
                for x, d, (i, j) in T
            ]

        def new(g):
            (i, j), (u, v), m, _, _ = g
            return (i, j, sub(u), sub(v)), sub(m)

        for k, t in enumerate(P["patterns"]):
            rec = t["pivot"]
            self.assertEqual(t["direct"]["rectangles"], [48, 0][k])
            self.assertEqual(rec["nonempty"], [38, 0][k])
            self.assertEqual(rec["systems"], [156, 175][k])
            L, M, S = bp.channels(bp.PATTERNS[k])
            A, B = old(L, inputs), old(M, reciprocals)
            den = prod(u * u - v * v for _, _, u, v in A + B)
            self.assertTrue(all(pair(a, b) % p == 1 for a, b in product(A, B)))
            U = {e[0]: e for e in bp.extend(M, L, bp.Y, bp.X)}
            V = {e[0]: e for e in bp.extend(L, M, bp.X, bp.Y)}
            self.assertEqual(len(U) * len(V), rec["crossings"])
            group = list(bp.symmetries(L, M))
            for f, g in group:
                for i, j in product(range(16), repeat=2):
                    self.assertEqual(sign(i, j), sign(f[i] ^ f[0], g[j] ^ g[0]))
            live = set()
            covered = set()
            for (l, r), _, _, dim, basis in rec["records"]:
                X, Y = U[tuple(l)], V[tuple(r)]
                a, d = new(X)
                b, e = new(Y)
                F, Z = bp.mixed(X, Y, S)
                self.assertEqual(sub(F), (pair(a, b) - d * e) % p)
                self.assertEqual(sub(X[3]), (pair(a, B[2]) - d) % p)
                self.assertEqual(sub(Y[3]), (pair(A[2], b) - e) % p)
                T = [[pair(u, v, True) % p for v in B + [b]] for u in A + [a]]
                self.assertEqual((det(T) - den * sub(Z)) % p, 0)
                region = bp.orbit((tuple(l), tuple(r)), group)
                covered.update(region)
                if dim >= 0:
                    live.update(region)
                else:
                    self.assertEqual(basis, "1")
            offered = set(product(U, V))
            self.assertFalse(offered - covered)
            self.assertEqual(
                live & offered, {(tuple(x), tuple(y)) for x, y in rec["edges"]}
            )
            self.assertFalse(
                any(
                    set(a).isdisjoint(b)
                    and set(c).isdisjoint(d)
                    and (a, d) in live
                    and (b, c) in live
                    for (a, c), (b, d) in combinations(live & offered, 2)
                )
            )


class Return(unittest.TestCase):
    def test_geometric_ratios(self):
        old = json.loads((ROOT / "campaign59/pentagon.json").read_text())
        for side, site, labels in (("rows", 0, "r"), ("columns", 2, "s")):
            M = old["maps"][site]
            r = R["gold"][side]
            self.assertEqual(r["conic"], sorted(old[labels]))
            self.assertEqual(len(r["triples"]), 10)
            self.assertEqual(
                set(map(tuple, r["triples"])), set(combinations(r["conic"], 3))
            )
            V = [[Golden(*m[i]) for m in M[-2:]] for i in r["conic"]]

            def wedge(i, j, V=V):
                return V[i][0] * V[j][1] - V[i][1] * V[j][0]

            ratio = Golden(1, -1)
            self.assertEqual(
                wedge(3, 2) * wedge(1, 4), ratio * wedge(1, 3) * wedge(4, 2)
            )
            self.assertTrue(all(wedge(i, j) for i, j in combinations(range(5), 2)))
            self.assertEqual(r["cross_ratio"], [1, -1, 1])
            self.assertEqual(R["nine"][side]["cross_ratio"], [1, 2, 1])
            self.assertEqual(R["nine"][side]["pairs"], r["pairs"])
            for (i, j), weights in zip(r["pairs"], r["weights"]):
                for x, (a, b, d) in zip([i, j], weights):
                    self.assertEqual(
                        sum(
                            Golden(*u[x]) * Golden(*v[x])
                            for u, v in zip(M, old["maps"][site + 1])
                        )
                        * d,
                        Golden(5 * a, 5 * b),
                    )
        self.assertEqual([R[f]["mixed_errors"] for f in ("gold", "nine")], [77, 70])

    def test_two_copy_readings(self):
        old = json.loads((ROOT / "campaign59/pentagon.json").read_text())
        H = np.array([[sign(i, j) for j in range(16)] for i in range(16)])
        P = np.asarray(old["maps"])
        I = np.eye(7, dtype=int).reshape(49)
        for k in (0, 1):
            A, B = P[2 * k : 2 * k + 2]

            def flatten(a, b):
                return (a[:, None, :] * b[None, :, :]).reshape(49, 16)

            x, y = A.transpose((2, 0, 1))
            s, t = B.transpose((2, 0, 1))
            a = (flatten(x, s) + flatten(y, t)) @ H
            b = (flatten(x, t) + flatten(y, s) + flatten(y, t)) @ H
            V = old[("s", "r")[k]]
            np.testing.assert_array_equal(a[:, V].sum(axis=1), 5 * (1 - k) * I)
            np.testing.assert_array_equal(b[:, V].sum(axis=1), -5 * I)
            self.assertTrue(np.all(a.sum(axis=1) == 0))
            self.assertTrue(np.all(b.sum(axis=1) == 0))
            # The rational and irrational row parts together have rank 15
            # already modulo seven.
            M = np.vstack((a, b)) % 7
            rank = 0
            for j in range(16):
                p = next((i for i in range(rank, len(M)) if M[i, j]), None)
                if p is None:
                    continue
                M[[p, rank]] = M[[rank, p]]
                M[rank] = M[rank] * pow(int(M[rank, j]), -1, 7) % 7
                M[rank + 1 :] = (M[rank + 1 :] - M[rank + 1 :, j : j + 1] * M[rank]) % 7
                rank += 1
            self.assertEqual(rank, 15)
            for shift in range(5):
                W = V[shift:] + V[:shift]
                A0 = a[:, V] @ (a[:, W] + b[:, W]).T - b[:, V] @ b[:, W].T
                A1 = b[:, V] @ a[:, W].T - a[:, V] @ b[:, W].T
                np.testing.assert_array_equal(A0, -5 * np.outer(I, I))
                self.assertFalse(A1.any())

    def test_seven(self):
        rec = D["seven"]
        A = np.array([[Q(t) for t in row] for row in rec["stencils"]])
        self.assertTrue(det(A[:, :4]))
        for row in A:
            self.assertEqual(
                [sum(z * t**k for t, z in enumerate(row, 1)) for k in range(4)],
                [1, 0, 1, 0],
            )
        vals = []
        for _, raw in rec["samples"]:
            B = np.array([[Q(x) for x in row] for row in raw])
            self.assertTrue(all(x * w == y * z for x, y, z, w in B))
            np.testing.assert_array_equal(A @ B, [[1, 0, 0, 1]] * 4)
            self.assertEqual(B[1, 0] + B[1, 3], 5)
            vals.append(B[2, 0] + B[2, 3])
        self.assertEqual(vals, [5 * 2, Q(14, 3)])

    def test_projective_price(self):
        for u, raw in D["seven"]["samples"]:
            B = np.array([[Q(x) for x in row] for row in raw])
            for i, j in combinations(range(7), 2):
                predicted = Q(
                    (1 + u * (i + 1)) * (1 + u * (j + 1)) * (i - j) ** 2, 1 - u * u
                )
                x, y, z, w = B[i] + B[j]
                self.assertEqual(predicted, x * w - y * z)
            self.assertNotEqual((1 + 2 * u) * (1 + 3 * u) % 3, 0)
        for k in range(1, 9):
            b = Q(1, 3**k)
            slots = [(0, 1, 0), (0, 0, b)] + [(t, t * t, 1) for t in range(1, 4)]
            duality = [
                (a * d * 2 - x * w - y * z) * 3**k
                for (a, x, y), (d, z, w) in combinations(slots, 2)
            ]
            self.assertIn(-1, duality)
            self.assertTrue(all(Q(t).denominator == 1 for t in duality))
            e = (k + 1) // 2
            # Rigid lower bound from the first two traces against their product.
            self.assertNotEqual((b * 3 ** (2 * e - 2)).denominator, 1)
            for a, x, y in slots:
                self.assertEqual(a * a, x * y)
                self.assertEqual(Q(x * 3 ** (e - k // 2)).denominator, 1)
                self.assertEqual(Q(y * 3 ** (e + k // 2)).denominator, 1)


if __name__ == "__main__":
    unittest.main()

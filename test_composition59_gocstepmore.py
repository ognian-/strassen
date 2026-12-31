"""Independent checks for the late script, marked terms, diagrams and repeated pentagons."""

import unittest
from itertools import combinations, product

from composition.fiftyseven.choicesbase import past


class ContextTransferTests(unittest.TestCase):
    def test_exact_three(self):
        J = past(59, "gocstepthree")
        t = [x[1:] for x in past(56, "sevenlabels")["packed"] if x[0] == 7][26]
        C = [0, 0, 0]
        used = set()
        accum = [0] * 8
        cost = 0
        for (f, d, a, b), record in zip(J["moves"], J["registers"], strict=True):

            def check(side, mask):
                self.assertTrue(mask and (mask.bit_count() == 1 or (side, mask) in C))

            if f in "xy":
                check(f, a)
                check(f, b)
                C[d] = (f, a ^ b)
                cost += 1
            else:
                if f == "s":
                    self.assertEqual((C[d][0], C[a][0]), ("p", "p"))
                    C[d] = ("p", C[d][1] ^ C[a][1])
                    cost += 1
                else:
                    self.assertNotIn(a, used)
                    used.add(a)
                    check("x", t[a] & 511)
                    check("y", (t[a] >> 9) & 511)
                    C[d] = ("p", 1 << a)
                for k, v in enumerate(accum):
                    if b >> k & 1:
                        self.assertFalse(C[d][1] & v)
                        cost += bool(v)
                        accum[k] |= C[d][1]
            self.assertEqual([list(z) if z else None for z in C], record)
        self.assertEqual(used, set(range(15)))
        self.assertEqual(
            accum,
            [
                sum(((v >> (18 + k)) & 1) << j for j, v in enumerate(t))
                for k in range(8)
            ],
        )
        self.assertEqual(cost, 41)

    def test_pentagon_square(self):
        from composition.fiftynine.gocstepphi import operator

        P = operator()
        rows = [P[tuple(key)] for key in past(59, "gocstepphi")["matrix"][2]]
        scale = [(1, 0, 1, 1, 2)[j.bit_count()] for j in range(16)]
        shadow = [(0, 1, 1, 2, 3)[j.bit_count()] for j in range(16)]

        def dim(W):
            B = {}
            for t in W:
                w = list(t)
                for j, q in B.items():
                    w = [(a - w[j] * b) % 101 for a, b in zip(w, q, strict=True)]
                j = next((k for k, q in enumerate(w) if q % 101), None)
                if j is not None:
                    B[j] = [(q * pow(w[j], -1, 101)) % 101 for q in w]
            return len(B)

        def pair(t, u):
            w = [0] * 16
            for i, j in product(range(16), repeat=2):
                v = i & j
                k = v
                while True:
                    w[(i ^ j) | k] += t[i] * u[j]
                    if not k:
                        break
                    k = (k - 1) & v
            return w

        def read(t, s):
            return sum(a * b for a, b in zip(t, s, strict=True))

        self.assertEqual(dim(rows), 15)
        H = []
        for t, u in product(rows, repeat=2):
            z = pair(t, u)
            self.assertEqual(read(z, shadow), 0)
            self.assertEqual(read(z, scale), read(t, scale) * read(u, scale))
            H.append(z)
        self.assertEqual(dim(H), 15)
        self.assertEqual(dim(H + [[1] + [0] * 15]), 15)

    def test_marks(self):
        rows = past(56, "sevenlabels")["packed"]
        add = past(58, "rightsets_rank")["flips"]
        for W in [x[1:] for x in rows] + [v[3] for v in add]:
            self.assertEqual(
                [
                    q
                    for q in W
                    if (q & 511) == 195 or (q >> 9 & 54).bit_count() % 2 or q >> 18 & 4
                ],
                [195 + 32 * 512 + 6 * 512**2],
            )
        for g, _, _, V, _ in past(59, "gocstepmatrix")["policies"].values():
            self.assertEqual(g, 2)
            for _, _, _, menu in V:
                pairs = [
                    (x, y)
                    for (x, _), (y, _) in combinations(menu, 2)
                    if x | y == 2**32 - 1
                ]
                self.assertEqual(pairs, [(0x55555555, 0xAAAAAAAA)])

    def test_last_metric_gap(self):
        from fractions import Fraction as Q

        from composition.fiftynine import gocstep as g

        N = (4, 3, 2, 3, -2, 0, -4, -3, 3, 4, 0, 2, -3, -2, -3, -4)
        extra = (
            (5,),
            (10,),
            (2, 2, 0, -1),
            (4, 2, 0, 1),
            (11, 2, 15, 1),
            (13, 2, 15, -1),
            (8, 4, 0, -3),
            (1, 4, 0, -3),
        )
        P = g.purchase(g.I, g.I)
        for t in extra:
            x = [0] * 16
            if len(t) == 1:
                x[t[0]] = 1
            else:
                i, a, j, b = t
                self.assertTrue(i // 4 == j // 4 or i % 4 == j % 4)
                x[i], x[j] = a, b
            P = P + [tuple(x)]

        def dot(t):
            return sum(a * b for a, b in zip(N, t, strict=True))

        self.assertEqual(dot(N), 134)
        self.assertTrue(all(not dot(t) for t in P))
        R = g.mm(g.S, g.T)
        W = [g.I, R, g.mm(R, R), g.S, g.T, g.mm(R, g.S)]
        for t in (Q(0), Q(9, 5000), Q(1, 16)):
            Y = tuple(a + t * b for a, b in zip(g.D, g.E, strict=True))
            rows = g.response(g.I) + [
                row for h in W for row in g.response(g.mm(h, g.mm(Y, g.inv(h))))
            ]
            desired = [
                tuple(q - Q(dot(z), 134) * n for q, n in zip(z, N, strict=True))
                for z in rows
            ]
            self.assertEqual(max(abs(dot(z)) for z in rows), 6 * t)
            B, _idx = g.basis(P + [N])
            self.assertEqual(len(B), 16)
            rep = g.solve(P + [N], desired)
            self.assertTrue(all(not v[-1] and sum(map(abs, v)) < 100 for v in rep))
            self.assertEqual(
                4 * Q(24 + 16 * t + 5 * t * t, 18) < 2 * (t * 1000) ** 2, bool(t)
            )
        self.assertLess(Q(9, 5) ** 2, Q(67, 18))

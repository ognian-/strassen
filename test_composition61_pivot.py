"""Independent short certificate checks for the LXI changes of observer."""

import functools
import operator
import unittest
from collections import Counter
from fractions import Fraction
from itertools import product

from composition.fortyseven.common import past


def panel(name):
    return past(61, "pivot" + name)


def rank(vectors):
    p = {}
    for v in vectors:
        while v:
            i = v.bit_length()
            if i not in p:
                p[i] = v
                break
            v ^= p[i]
    return len(p)


def images(d):
    return [
        [
            sum(
                ((x >> (i ^ (h + 1)) ^ (d >> (4 * h + i) & x >> i)) & 1) << i
                for i in range(4)
            )
            for h in range(3)
        ]
        for x in range(16)
    ]


class PivotTests(unittest.TestCase):
    def test_shared_turns(self):
        D = panel("normal")
        self.assertEqual(D["ranks"], [[6, 1], [8, 159], [10, 2432], [12, 1504]])
        self.assertEqual(D["carry"][-1], [4095, [[3, 8], [4, 32], [5, 296], [6, 176]]])
        self.assertEqual([x[0] for x in D["control"]], [10, 9])
        for d, ranks, _, profile in D["survivors"]:
            self.assertGreaterEqual(sum(ranks), 20)
            # Directly enumerate the seven inputs modulo two, grouping by
            # their three coefficients rather than projecting the old bins.
            I = images(d)
            hist = Counter()
            for p, q in product(range(16), repeat=2):
                use = []
                for x, (a, b, c) in enumerate(I):
                    if rank((a, b, a ^ b ^ c)) <= 1:
                        use.extend((x, 16, 32))
                    z = a ^ b ^ c
                    for y in range(4):
                        if (a ^ p) == (z if y & 1 else 0) and (b ^ q) == (
                            z if y & 2 else 0
                        ):
                            use.append(x | (y << 4) | 64)
                hist[rank(use)] += 1
            self.assertEqual(dict(profile), hist)
            self.assertLessEqual(max(hist), 5)

    def test_unbounded_polar(self):
        D = panel("unit")
        self.assertEqual(D["search"][:3], [48, 690, [[2, 178152], [3, 8]]])
        _, _, P, _ = D["search"][-1]
        for a, b, c, d in P:
            self.assertEqual(a * d, b * c)
        cols = [
            tuple(
                sum(P[k][i] * (-1) ** ((k & j).bit_count()) for k in range(4))
                for i in range(3)
            )
            for j in range(4)
        ]
        self.assertEqual(
            cols, [(-59, -40, 48), (15, 18, -10), (-3, -8, 0), (91, 30, -82)]
        )

        def det(x, y, z):
            a, b, c = x
            u, v, w = y
            p, q, r = z
            return a * (v * r - w * q) + b * (w * p - u * r) + c * (u * q - v * p)

        self.assertEqual(det(*cols[:3]), 352)
        r = Fraction(-11768, 6655)
        s = 4 * Fraction(1574, 1331)
        for i in range(3):
            y, z = cols[(i + 1) % 3], cols[(i + 2) % 3]
            m, v, k = det((1, 0, 0), y, z), det((0, 1, 1), y, z), -det(cols[-1], y, z)
            self.assertEqual(k * (m * r + v * s), -4 * (m * m + 2 * m * v - 4 * v * v))

    def test_ninth(self):
        for d in panel("orbits"):
            self.assertEqual(
                len(set(functools.reduce(operator.iadd, d["orbits"], []))), 15
            )
            for record in d["prices"]:
                self.assertEqual(record["rank7"], 15)
                self.assertEqual(record["sizes"], [45, 56])
                self.assertEqual(
                    sum(record["VV"]), 5 if record["slope"] in (1, 4) else 0
                )
                for w in record["controls"] + record["payment"]:
                    A, B, C, D = [w[i : i + 5] for i in range(0, 20, 5)]
                    self.assertEqual(
                        sum((x != y) for x, y in zip(B, C, strict=True)), 0
                    )
                    self.assertEqual(
                        [x - y - z for x, y, z in zip(A, B, D, strict=True)], [15] * 5
                    )
                    X, Y, U, V, Z = w[20:]
                    self.assertEqual((X, Y), (U, V))
                    self.assertEqual(X - 3 * Y + Z, 15)
                    self.assertEqual(sum(A), 6 * X - 3 * Y + 2 * Z)
                    self.assertEqual(sum(B), 2 * X + 4 * Y - Z)

    def test_trace(self):
        D = panel("conic")
        for (a, b), rows in D["projections"]:
            for j, u, m in rows:
                t = Fraction(m) / (j + 1) ** 2
                self.assertEqual((t - 1) * a, (j - t) * b)
        self.assertEqual(D["projections"][0][1][0][1], D["projections"][1][1][0][1])
        self.assertNotEqual(D["projections"][0][1][0][2], D["projections"][1][1][0][2])
        for bank in D["labelled"]:
            for m, _, classes in bank["permutations"]:
                for s, g in enumerate(classes, 1):
                    self.assertEqual(
                        {tuple(x) for x in g},
                        {
                            tuple((i + r * s * j) % 5 for j in range(5))
                            for i in range(5)
                            for r in (-1, 1)
                        },
                    )

    def test_rectangles(self):
        D = panel("rect")
        A, B = D["two"], D["three"]
        self.assertEqual(
            [A["charts"], len(A["viable"]), A["pairs"], len(A["surviving"])],
            [136, 28, 219, 15],
        )
        self.assertEqual(
            [
                B["charts"],
                list(map(len, B["one"])),
                B["pairs"],
                len(B["crossed"]),
                len(B["surviving"]),
            ],
            [[48, 30], [21, 20], 420, 18, 8],
        )
        self.assertEqual({q[1] for _, _, q in A["surviving"]}, {"a-b+2,b^2-4*b-1"})
        self.assertEqual(
            {q[1] for _, q in B["surviving"]},
            {
                "2*a-b+5,b^2-10*b+5",
                "2*a-b-5,b^2+10*b+5",
                "2*a+3*b-7,3*b^2-6*b+7",
                "2*a+3*b+7,3*b^2+6*b+7",
                "5*b^2+2*a-2*b-1,a*b-a+3*b+1,a^2+4*a-10*b-3",
                "5*b^2-2*a+2*b-1,a*b+a-3*b+1,a^2-4*a+10*b-3",
            },
        )
        for b in range(3):
            u = (
                (b**3 + 3 * b * b - 21 * b - 13) * (b - 1) ** 2
                - 2 * (b + 3) ** 2
                - 8 * (b + 3) * (b - 1)
            )
            v = (5 * b * b - 2 * b - 1) * (1 - b) + 2 * (3 * b + 1)
            self.assertTrue(u % 3 and v % 3)
        for i, t in enumerate(("two", "three")):
            old = past(60, "batchdistance")["partial"][i]
            self.assertEqual(D[t]["control"], old["P"] + old["Q"])

        def assignments(o):
            k, l, b, c = o
            return [(k, c), (l, -b)]

        def sign(u, v):
            return (-1) ** ((u & v).bit_count())

        P = [(0, 1, -1, -1), (2, 6, 0, 1), (7, 14, -1, -1)]
        Q = [(0, 8, 1, 0), (2, 6, 0, 1), (11, 12, 1, 1)]
        U = [
            [
                sum(
                    p * q * sign(i, j)
                    for i, p in assignments(x)
                    for j, q in assignments(y)
                )
                % 3
                for y in Q
            ]
            for x in P
        ]
        self.assertEqual(U, [[0, 0, 1], [2, 2, 1], [2, 0, 1]])

    def test_physical(self):
        D = panel("mixed")
        self.assertEqual(len(D["masks"]), 28)
        history = Counter()
        lower = []
        for d in D["masks"]:
            lower.append(sum(v[-1] for v in d["obstructions"]))
            self.assertEqual(d["changes"][0][0], [1, -1])
            self.assertEqual(len(d["changes"]), 1)
            for side, _, rows, _ in d["tests"]:
                mode, cell, _, (state, _) = rows[-1]
                history[side, state, mode] += 1
                self.assertEqual(len(rows), 4 if state == "unit" else 3)
                self.assertNotEqual(cell, d["cycle"][1])
        self.assertEqual(
            history,
            {
                (0, "unit", 0): 28,
                (1, "unit", 0): 5,
                (1, "unit", 1): 14,
                (1, "split", 0): 9,
            },
        )
        self.assertEqual([min(lower), max(lower)], [16, 50])
        for _, (quote, _), (audit, _) in D["scripts"]:
            self.assertEqual(quote, sorted([*range(1, 16, 2), 14]))
            self.assertTrue(all(x.bit_count() >= 3 for x in audit))
        loop = next(z for z in D["loops"] if z[:2] == [4, 6])
        self.assertEqual(loop[-1][1], [])
        self.assertEqual([s for s in loop[-1][0] if s.bit_count() == 1], [2, 4])
        self.assertEqual(
            [(i, j) for i, j, _, (_, z) in D["loops"] if i < j and z], [(3, 6), (4, 7)]
        )

    def test_packed(self):
        D = panel("packed")
        for d in D["placements"]:
            self.assertEqual(d["rank7"], 35)
            self.assertTrue(all(d["wrong_order"]))
            for p, q in zip(*d["orders"], strict=True):
                self.assertFalse(any(x * y for x, y in zip(p, q, strict=True)))
            for w, *cols in d["orders"]:
                self.assertEqual(sum(w), 1)
                for j in range(5):
                    a, b = (j - 1) % 5, (j + 1) % 5
                    self.assertEqual(
                        sum(c[j] for c in cols[:5]), 3 * w[j] + w[a] + w[b]
                    )
                    for u, v in zip(cols[:5], cols[5:], strict=True):
                        self.assertEqual(sum(u), 1)
                        self.assertEqual(v[j], w[j] + w[a] + w[b] - u[a] - u[b])
        self.assertEqual(len(D["local"]), 17)
        for _, _, rows in D["local"]:
            for v in rows:
                self.assertLessEqual(v[1] + v[3], 0)
        H = D["volumes"]
        self.assertEqual(len(H["matchings"]), 11)
        self.assertEqual(H["covered"][-1], 0)
        self.assertEqual(sum(H["covered"]), 121)
        for row in H["adjugate"]:
            self.assertEqual(
                sum(
                    x
                    for x, (a, b) in zip(row, H["pairs"], strict=True)
                    if b - a in (1, 4)
                ),
                0,
            )

    def test_marginals(self):
        for d in panel("blocks"):
            self.assertEqual(d["ranks"], [8, 8, 3, 5, 6, 11, 8, 15])
            p = d["permutation"]
            self.assertEqual(sum(x == i for i, x in enumerate(p)), 2)
            for i in range(len(p)):
                self.assertEqual(p[p[p[p[p[i]]]]], i)
            self.assertEqual(list(map(sum, zip(*d["signal"], strict=True)))[:2], [0, 0])

    def test_saturated(self):
        from composition.sixty.batchreturn import F, gaussian

        for board, prior in zip(panel("blocks"), panel("orbits"), strict=True):
            rows = [[F(*z) for z in r] for r in board["basis"]]
            V, E, D = prior["orbits"]
            p = F(*board["p"])
            plus = list(rows)
            for x, y in zip(E, D, strict=True):
                s = [F(0)] * 17
                s[x], s[y], s[0] = F(1), p - 1, -p
                plus.append(s)
            for k in range(5):
                s = [F(0)] * 17
                for i, x in enumerate(V):
                    s[x] = F(*board["signal"][(k + i) % 5])
                plus.append(s)
            self.assertEqual(len(gaussian(plus)[0]), 8)
            self.assertEqual(len(gaussian(plus[-5:])[0]), 2)
            dual = [[z.conjugate() for z in s] for s in plus[-5:]]
            self.assertEqual(len(gaussian(plus[-5:] + dual)[0]), 4)
        remain = []
        for n in range(28, 33):
            choices = [(r, s) for r, s in product(range(17), repeat=2) if r + s >= n]
            for (r, s), (t, u) in product(choices, repeat=2):
                if (s == 16 and t > 12) or (u == 16 and r > 12):
                    continue
                if max(s, u) == 16:
                    remain.append([n, r, s, t, u])
                    continue
                loss = [6, 5, 0, 0][r - 13]
                self.assertGreater(2 * n - 2 * r - s - loss, 7)
        self.assertEqual(remain, [[28, 12, 16, 12, 16]])

    def test_reverse(self):
        D = panel("reverse")
        self.assertEqual(D["exchange"], [4, []])
        x = D["reversed"]
        self.assertEqual(
            [x["charts"], len(x["viable"]), x["pairs"], len(x["surviving"])],
            [136, 13, 54, 35],
        )
        self.assertEqual(
            [u for p, u in x["viable"] if p[0] == p[1]], [[0, "a-5*b+2,5*b^2-1"]]
        )
        self.assertEqual(
            {q[1] for _, _, q in x["surviving"]}, {"a-b+2,b^2-4*b-1", "a-5*b+2,5*b^2-1"}
        )

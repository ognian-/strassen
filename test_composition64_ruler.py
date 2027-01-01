"""Independent moment evaluation, ambiguity checks and exact tangent bills for LXIV."""

import json
from fractions import Fraction as Q
from itertools import combinations, permutations
from math import ceil, prod
from pathlib import Path
from unittest import TestCase

from composition.sixtyfour.ruler import cone
from composition.sixtyone.displacedphase import PRICE, T


def archive(j, name):
    return json.loads(
        (Path(__file__).parent / f"artifacts/campaign{j}/{name}.json").read_text()
    )


def ray(v):
    s = next(x for x in v if x)
    return tuple(x / s for x in v)


E = tuple(combinations(range(4), 2))
M = (0, 1, 0)


def chart(x):
    B = [Q(1, prod(t - u for u in x if t != u)) for t in x]
    V = [tuple(b * t**j for j in range(3)) for t, b in zip(x, B, strict=True)]
    A = [t * (t - sum(x)) for t in x]

    def swap(i, j):
        return tuple(
            v + (A[j] - A[i]) * (a - b) for a, b, v in zip(V[i], V[j], M, strict=True)
        )

    return V, A, [swap(i, j) for i, j in E]


class TestRuler(TestCase):
    def setUp(self):
        self.data = archive(64, "ruler")

    def test_lower_pairs(self):
        omitted = set()
        for r, s, absent, weak in self.data["lower"]:
            v, a, X = chart(r)
            Y = chart(s)[-1]
            self.assertNotEqual(r, s)
            self.assertEqual(
                M,
                tuple(
                    sum(q * t for q, t in zip(a, z, strict=True))
                    for z in zip(*v, strict=True)
                ),
            )
            self.assertEqual(absent, [j for j in range(6) if X[j] == Y[j]])
            self.assertEqual(weak, [j for j in range(6) if ray(X[j]) == ray(Y[j])])
            for p in permutations(range(4)):
                missed = [
                    tuple(sorted((p[u], p[v])))
                    for k, (u, v) in enumerate(E)
                    if k not in weak
                ]
                omitted.add(tuple(sorted(missed)))
        self.assertEqual(omitted, set(combinations(E, 2)))
        W = []
        for r in ((-6, -1, 1, 6), (-3, -2, 2, 3)):
            V, A, _ = chart(r)
            W.append(
                [
                    ray(
                        tuple(
                            sum(A[p[j]] * V[j][k] for j in range(4)) for k in range(3)
                        )
                    )
                    for p in permutations(range(4))
                ]
            )
        self.assertEqual(W[0], W[1])

    def test_planar_ambiguity(self):
        r, t, g, delta, j, k, jp, kp = self.data["collinear"]
        t, g, delta, j, k, jp, kp = map(Q, (t, g, delta, j, k, jp, kp))
        V, A, X = chart(r)
        self.assertEqual(4 * A[3], sum(A))

        def diff(i):
            return [(V[i][h] - V[0][h]) / delta for h in (0, 2)]

        a, b = diff(1)
        c, d = diff(3)
        self.assertEqual(diff(2), [t * a, t * b])
        self.assertEqual((j, k), ((a * d + b * c) / 2, c * d))
        self.assertNotEqual((j, k), (jp, kp))
        v = (t - 2) / (2 * t - 1)
        self.assertEqual(t * (2 - t) / (2 * t - 1), v * (2 - v) / (2 * v - 1))
        self.assertEqual((j, k), cone(t, g / delta))
        self.assertEqual((jp, kp), cone(v, g / delta))
        self.assertEqual(g, -delta * a * X[0][1] / X[0][0])
        for t in map(Q, ("-4/7", "11/13", "12/5")):
            v = (t - 2) / (2 * t - 1)
            for g in map(Q, ("1/19", "-22/9", "0")):
                j, k = cone(t, g)
                jp, kp = cone(v, g)
                self.assertEqual(
                    (k - kp) * (2 * t - 1) + 2 * t * (t - 2) * (j - jp),
                    -8 * t * (t - 2) * (t - 1) * (t + 1) * g / (t * t - t + 1),
                )

    def test_common_height(self):
        h = [0, 0]
        paid = []
        for R, P, Q0 in zip(
            self.data["budget"],
            archive(61, "displacedphase"),
            archive(62, "displacedphase"),
            strict=True,
        ):
            sign, (a, b, c, d), late, rows = R
            self.assertEqual(sign, Q0["sign"])
            self.assertEqual(b * c - a * d, 1)
            low, high = map(Q, Q0["intervals"][:2])
            self.assertLess(Q(a, b), low)
            self.assertLess(high, Q(c, d))
            self.assertEqual(-Q(late["b"]), Q(a + c, b + d))
            self.assertTrue(low < -Q(late["b"]) < high)
            early = {j: Q(q[1]) for j, q in P["designs"]["localone"].items()}
            both = []
            for n, (w, z, inv, upper, (fee, _)) in enumerate(rows):
                early["b"] = Q(w)
                both.append(early.copy())
                height = 0
                charges = []
                for name, r in early.items():
                    s = Q(late[name])
                    height = max(
                        height,
                        abs(r.numerator),
                        r.denominator,
                        abs(s.numerator),
                        s.denominator,
                    )
                    unit = [
                        ((1 - x * x) / (1 + x * x), 2 * x / (1 + x * x))
                        for x in (Q(0), Q(1), r, s)
                    ]
                    charges.extend(
                        1 / abs(u * y - x * v)
                        for (u, v), (x, y) in combinations(unit, 2)
                    )
                self.assertEqual(height, z)
                self.assertEqual(max(charges), Q(inv))
                self.assertEqual(ceil(max(charges)), 140805 + n)
                self.assertLess((fee + 10**6) * PRICE, upper * T)
                h[n] = max(h[n], z)
            paid.append(both)
        self.assertEqual(paid[0], paid[1])
        self.assertEqual(h, [2112082, 501461])

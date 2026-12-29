import unittest
from collections import Counter
from fractions import Fraction
from itertools import combinations, product

from composition.fiftyfive.turnboard import board, certificates
from composition.fiftyseven import aheadreach, signedcover
from composition.fiftysix.ahead import CYCLE
from composition.fortyseven.common import past


class Late(unittest.TestCase):
    def test_signed_cover(self):
        D = certificates()
        G = board()[1]
        H = D["joint_sites"]
        answer = past(57, "signedcover")
        for case, name in zip(signedcover.examples(), ("original", "all"), strict=True):
            pay = answer[name]
            k, K = case["scale"], case["coverage"]
            coverage = Counter()
            images = [Counter() for _ in range(5)]
            for I, n, *r in case["columns"]:
                self.assertEqual(sum(D["dual"][i] for i in I), 5)
                for x, y in combinations(I, 2):
                    self.assertFalse(G[H[x]] >> H[y] & 1)
                for x in I:
                    coverage[x] += n
                    for j, v in enumerate(r):
                        images[j][x] += v
            self.assertEqual(coverage, Counter({i: K for i in range(92)}))
            for j, A in enumerate(CYCLE):
                self.assertEqual(images[j], Counter({x: k for x in A}))
            self.assertEqual(
                Fraction(*pay["tariff"]) + Fraction(*pay["saving"]),
                Fraction(189**2, 25),
            )
            U, V, a, b, w = pay["limiting"]
            self.assertLess((pay["copies"] - 1) * a * b, w)
            self.assertLessEqual(w, pay["copies"] * a * b)
            self.assertTrue(U and V)

    def test_all_rectangles(self):
        for E in signedcover.examples():
            M = E["columns"]
            R = E["coverage"] // E["scale"]
            duty = 3 if R == 16 else 5
            old = 0
            new = E["scale"] ** 2
            for u, v in product(M, repeat=2):
                count = duty * u[1] * v[1]
                old += count
                for j, q in enumerate([3, 0, 2, 4, 1]):
                    count -= u[2 + j] * v[2 + q]
                self.assertGreaterEqual(count, 0)
                new += count
            self.assertEqual(old - new, E["scale"] ** 2 // 25)

    def test_full_delayed(self):
        T, G = board()
        A = past(57, "aheadreach")
        front = [tuple(t) for t in A["front"]]
        V = sorted(set().union(*T))
        W = aheadreach.fill(G, V, front)
        self.assertEqual(A["pairs"], 609**2)
        self.assertEqual(len(W), A["full"]["size"])
        self.assertEqual(A["moving"], 704)
        # Reconstruct possible centres, without using the conflict graph in the test.
        centers = [0] * 625
        for j, L in enumerate(T):
            for x in L:
                centers[x] |= 1 << j
        self.assertFalse(
            any(
                centers[x] & centers[i] and centers[y] & centers[j]
                for (x, y), (i, j) in combinations(W, 2)
            )
        )

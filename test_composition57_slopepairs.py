from itertools import combinations, combinations_with_replacement
from math import gcd
from unittest import TestCase

from composition.fiftyseven import jointforms as j, slopepairs as s
from composition.fortyseven.common import past


def vector(limit):
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def visit(pool):
        ans = set()
        for (x, y), (u, v) in combinations_with_replacement(pool, 2):
            for d in (-1, 1):
                a, b = x + d * u, y + d * v
                if a < 0 or (a == 0 and b < 0):
                    a, b = -a, -b
                if a and b:
                    g = gcd(a, b)
                    ans.add((max(a, abs(b)) // g, min(a, abs(b)) // g))
                if len(pool) < limit + 2 and (a or b) and (a, b) not in pool:
                    ans.update(visit(tuple(sorted((*pool, (a, b))))))
        return ans

    return visit(((0, 1), (1, 0)))


class SumSystems(TestCase):
    def test_exact_systems(self):
        D = past(57, "slopepairs")
        A = {(1, 1)}
        forward = A.copy()
        for k, r in enumerate(D, 1):
            for W, L in r["systems"]:
                self.assertEqual(len(L), k)
                self.assertEqual(sorted(set(W)), W)
                self.assertEqual(gcd(*W), 1)
                self.assertTrue(all(W[i] + W[j] == W[v] for i, j, v in L))
                self.assertEqual(abs(s.det(s.matrix(L, k + 1, 0))), W[0])
            for a, b, i, w in r["fresh"]:
                self.assertNotIn((a, b), A)
                self.assertTrue({a, b} <= set(r["systems"][i][0]))
                A.add((a, b))
                if w:
                    for m, x in enumerate(w[1:], 1):
                        self.assertTrue(
                            any(
                                x in [v + t, abs(v - t)]
                                for v, t in combinations_with_replacement(w[:m], 2)
                            )
                        )
                    self.assertTrue({a, b} <= set(w))
            forward.update(map(tuple, r["scaled_first"]))
            self.assertEqual(set(map(tuple, r["exclusive"])), A - forward)
            self.assertEqual(r["counts"], [len(A), len(forward), len(forward)])
            if k <= 4:
                self.assertEqual(vector(k), forward)

    def test_short_independent_census(self):
        D = past(57, "slopepairs")
        # All increasing value sets through three loops. No pivot order.
        for n in range(2, 5):
            H = set()
            for W in combinations(range(1, 2 ** (n - 1) + 1), n):
                if gcd(*W) > 1:
                    continue
                eq = list(s.equations(W))
                if any(s.det(s.matrix(F, n, 0)) for F in combinations(eq, n - 1)):
                    H.add(W)
            self.assertEqual(len(H), D[n - 2]["search"][1])

    def test_physical(self):
        z = past(57, "jointforms")
        D = past(57, "slopepairs")
        p = z["clock"]
        self.assertEqual(p, 733)
        v, w = [b for a, b in z["marks"]]
        self.assertEqual((v, w), (520, 76))
        for h in range(1, 7):
            self.assertTrue({v, w}.isdisjoint(j.slopes(D, p, h, True)))
        self.assertIn(v, j.slopes(D, p, 6, False))
        self.assertNotIn(v, j.slopes(D, p, 5, False))
        self.assertEqual([x for x in range(1, p) if (8 * x - 1) % p == 0], [275])
        self.assertEqual(len(z["solutions"][0]), 1)
        self.assertEqual(len(z["solutions"][1]), 0)

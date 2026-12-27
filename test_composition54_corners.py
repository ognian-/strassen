"""Independent shell walks, early-list conflicts and exact Gram matrices."""

from itertools import combinations, product
from random import Random
from unittest import TestCase

import numpy as np

from composition.fiftyfour import _cornercert as cc
from composition.fiftyfour import _ringplans as rp
from composition.fiftyfour._ringmax import largest
from composition.fiftyfour.common import past


def walk(n):
    x = y = 0
    yield x, y
    left = n - 1
    dx, dy = 1, 0
    k = 1
    while left > 0:
        for _ in range(2):
            for _ in range(k):
                if left == 0:
                    return
                left -= 1
                x += dx
                y += dy
                yield x, y
            dx, dy = -dy, dx
        k += 1


def lists(places, r, n):
    seen = {}
    groups = {}
    H = [set() for _ in range(n)]
    for i, (x, y) in enumerate(places[:n]):
        S = set()
        for u in range(x - r, x + r + 1):
            for v in range(y - r, y + r + 1):
                if max(abs(x - u), abs(y - v)) == r and (u, v) in seen:
                    S.add(seen[u, v])
        for c in S:
            T = groups.setdefault(c, [])
            H[i].update(T)
            for j in T:
                H[j].add(i)
            T.append(i)
        seen[x, y] = i
    return H, list(groups.values())


class Corners(TestCase):
    def test_graph_search(self):
        rng = Random(1554)
        for n in range(2, 12):
            for _ in range(10):
                H = [0] * n
                for i, j in combinations(range(n), 2):
                    if rng.randrange(3):
                        H[i] |= 1 << j
                        H[j] |= 1 << i
                S = {1 << i for i in range(n)}
                for i in range(n):
                    S |= {u | (1 << i) for u in S if not u & ~H[i]}
                C, _ = largest(H)
                self.assertEqual(C.bit_count(), max(u.bit_count() for u in S))
                T, _ = largest(H, all_at=C.bit_count())
                self.assertEqual(
                    sorted(T), sorted(u for u in S if u.bit_count() == C.bit_count())
                )

    def test_columns(self):
        A = past(54, "ringcharge")
        self.assertEqual(
            [len(A["full"]), len(A["prefixes"]), A["exact"]], [156, 105, 136]
        )
        positions = list(walk(625))
        for R, r, q, m, lo, k, _, C, V in A["full"]:
            n = (2 * R + 1) ** 2
            # Reconstruct the reading lists from all earlier occurrences.
            E, stars = lists(positions, r, n)
            self.assertEqual(max(map(len, stars)), q)
            self.assertTrue(all(j in E[i] for i, j in combinations(C, 2)))
            self.assertEqual([len(C), len(set(V))], [m, k])
            self.assertTrue(all(len({V[j] for j in S}) == len(S) for S in stars))
            self.assertLessEqual(m, lo)
            self.assertLessEqual(lo, k)
            if 4 <= r <= R:
                self.assertEqual(lo > 8 * r, R >= r + 3)
            if (R, r) == (12, 4):
                F = list(range(n))
                for i, j, T in A["joined"]["equal"]:
                    self.assertNotEqual(i, j)
                    self.assertEqual(len(set(T)), 36)
                    self.assertTrue(set(T) <= E[i] & E[j])
                    self.assertTrue(all(v in E[u] for u, v in combinations(T, 2)))
                    a, b = F[i], F[j]
                    F = [b if x == a else x for x in F]
                W = A["joined"]["joined"]
                self.assertEqual(len(W), 38)
                H = {(F[i], F[j]) for i in range(n) for j in E[i]}
                self.assertTrue(all((i, j) in H for i, j in combinations(W, 2)))
        for n, r, q, k, l, C, V in A["prefixes"]:
            E, stars = lists(positions, r, n)
            self.assertEqual((q, k), (max(map(len, stars)), len(C)))
            self.assertEqual((k, l), (l, len(set(V))))
            self.assertTrue(all(j in E[i] for i, j in combinations(C, 2)))
            self.assertTrue(all(V[i] != V[j] for i, T in enumerate(E) for j in T))

    def test_box_bounds(self):
        archive = past(54, "cornerturn")
        for r, proof in enumerate(archive["boxes"], 1):
            for d, clique, V in proof:
                X = -max(0, d)
                Y = min(0, d)
                P = sorted(
                    (X - a, Y - b)
                    for a, b in product(range(2 * r + 1), repeat=2)
                    if min(a - X, b - Y) <= r
                )
                used = {}
                E = set()
                for i, (x, y) in enumerate(P):
                    for a, b in product(
                        range(x - r, x + r + 1), range(y - r, y + r + 1)
                    ):
                        if max(abs(x - a), abs(y - b)) == r and (max(a, b), b - a) < (
                            max(x, y),
                            y - x,
                        ):
                            J = used.setdefault((a, b), set())
                            E.update((j, i) for j in J)
                            J.add(i)
                self.assertEqual(len(P), len(V))
                self.assertTrue(all(pair in E for pair in combinations(clique, 2)))
                self.assertTrue(all(V[i] != V[j] for i, j in E))

    def test_sum_of_squares(self):
        for r in (2, 3, 4):
            expr, P = cc.squares(r)
            coords = sorted(
                {v for K, _, _ in expr for v in cc.members(r, K)}
                | {v for _, v, _ in expr}
            )
            D = {p: i for i, p in enumerate(coords)}
            T = sum(abs(t) for K, a, t in expr)
            H = np.zeros((T, len(D)), dtype=np.int64)
            j = 0
            for K, a, t in expr:
                I = [D[v] for v in cc.members(r, K)]
                H[j : j + abs(t), I] = T
                H[j : j + abs(t), D[a]] += 1 if t > 0 else -1
                j += abs(t)
            # Direct Gram calculation uses ordinary integer arithmetic.
            W = H.T @ H
            m = r * (2 * r + 1) + 1
            self.assertEqual(int(W.trace()), T**3 * m + T)
            self.assertEqual(int(W.sum() - m * W.trace()), T * (m + 1))
            self.assertTrue(all(W[D[p], D[q]] >= T for p, q in P))

    def test_larger_sides(self):
        rng = Random(2354)
        # Compare with the order in a literal walk, including both axis cuts.
        N = 125
        ids = {p: i for i, p in enumerate(walk((2 * N + 1) ** 2))}
        for r in (1, 2, 5, 14, 23, 51):
            for _ in range(90):
                R = r + 2 if r >= 5 else 110
                x, y = rng.randint(-R, R), rng.randint(-R, R)
                vals = [
                    (u, v)
                    for u, v in product(
                        range(max(-R, x - r), min(R, x + r) + 1),
                        range(max(-R, y - r), min(R, y + r) + 1),
                    )
                    if max(abs(u - x), abs(v - y)) == r and ids[u, v] > ids[x, y]
                ]
                for fun in (rp.global_name, rp.arm if r >= 5 else rp.small):
                    self.assertEqual(len({fun(r, u, v) for u, v in vals}), len(vals))

    def test_periods(self):
        for r in (2, 3, 5, 7, 9, 16, 24):
            lines = cc.crosses(r)
            self.assertEqual(len(lines), r * (2 * r + 1) + 1)
            for (x, y), (u, v) in lines:
                a, b = x - r, v - r
                for i, j in ((x, y), (u, v)):
                    self.assertEqual(max(abs(i - a), abs(j - b)), r)
                    self.assertLess((max(a, b), b - a), (max(i, j), j - i))

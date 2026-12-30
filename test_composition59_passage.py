"""Independent reachability, synchronous time layers, address roles, and binary counts."""

import unittest
from collections import defaultdict
from itertools import combinations, pairwise, product
from math import comb

from composition.fiftynine.reserve import early
from composition.fiftynine.wildcards import slots4
from composition.fortyseven.common import past


def adjacent(u, v):
    delta = [j for j in range(len(u)) if u[j] != v[j]]
    return (
        len(delta) == 2
        and delta[1] == delta[0] + 1
        and u[delta[0]] == v[delta[1]]
        and u[delta[1]] == v[delta[0]]
    )


def graph(D):
    R = {w: (p, q) for w, p, q in D["costs"]}
    G = {u: [v for v in R if adjacent(u, v)] for u in R}
    return R, G


def blocked(groups, R, G, date, cap, banned):
    A, B = groups
    todo = [(w, 0) for w in A]
    seen = set(todo)
    for u, h in todo:
        if u in B:
            return False
        for v in G[u]:
            d = h + 1 if R[v][date] else 0
            key = v, d if cap < 176 else 0
            if d <= cap and v not in banned and key not in seen:
                seen.add(key)
                todo.append(key)
    return True


def independent(R, G, limits, exclusion):
    """Correct labels until stable and reconstruct all optimal prefixes."""
    s = ("AaBbDCcd", 0, 0)
    goal = ("BbAaDCcd", 0, 0)
    P = {s: (0, 0)}
    back = defaultdict(set)
    todo = [s]
    for u in todo:
        v, x, y = u
        a, b = P[u]
        for w in G[v]:
            if w == exclusion:
                continue
            p, q = R[w]
            i = (x + 1) * bool(p)
            j = (y + 1) * bool(q)
            if i > limits[0] or j > limits[1]:
                continue
            node = (w, i, j)
            d = a + bool(p) + bool(q), b + 1
            if node not in P or P[node] > d:
                P[node] = d
                todo.append(node)
                back[node] = set()
            if P[node] == d:
                back[node].add(u)
    if goal not in P:
        return None, set()

    def allpaths(v):
        if v == s:
            yield (s[0],)
        for t in back[v]:
            for path in allpaths(t):
                yield path + (v[0],)

    return list(P[goal]), set(allpaths(goal))


class Passage(unittest.TestCase):
    def test_graph(self):
        D = past(59, "passage")
        R, G = graph(D)
        self.assertEqual(len(G), 176)
        for j, c in enumerate(D["clients"]):
            groups = c["groups"]
            all0 = set.union(*map(set, groups))
            cuts = []
            for cap, K, P in c["cuts"]:
                self.assertTrue(blocked(groups, R, G, j, cap, K))
                self.assertEqual(len(P), len(K))
                cuts.append(len(P))
                visited = set()
                for a in P:
                    self.assertIn(a[0], groups[0])
                    self.assertIn(a[-1], groups[1])
                    self.assertTrue(all(v in G[u] for u, v in pairwise(a)))
                    h = 0
                    A = set()
                    for w in a:
                        h = h + 1 if R[w][j] else 0
                        self.assertLessEqual(h, cap)
                        if h == 0 and w not in all0:
                            A.add(w)
                    self.assertTrue(A.isdisjoint(visited))
                    self.assertTrue(A.intersection(K))
                    visited.update(A)
            self.assertEqual(cuts, [[4, 5, 6, 6, 6, 6], [1, 2, 4, 6, 8, 8]][j])
        for p in D["joint"][0]["clean"]:
            self.assertEqual([sum(bool(R[w][j]) for w in p) for j in range(2)], [6, 9])
        self.assertEqual(len(D["joint"][0]["clean"]), 32)

    def test_classification(self):
        D = past(59, "passage")
        R, G = graph(D)
        W = past(59, "wildcards")
        for e, key in zip(D["joint"][:2], ["four", "eight"], strict=True):
            roles = W[key]
            banks = []
            for label, price, n in e["cases"]:
                score, T = independent(R, G, e["limit"], label)
                self.assertEqual((score, len(T)), (price, n))
                if T:
                    banks.append(T)
            actual = set(map(tuple, e["nested"]))
            self.assertTrue(all(not A.isdisjoint(actual) for A in banks))
            for t, clique in enumerate(e["cliques"]):
                sets = [{v[: t + 1] for v in banks[x]} for x in clique]
                self.assertTrue(all(not a & b for a, b in combinations(sets, 2)))
                self.assertEqual(len(clique), len({v[: t + 1] for v in actual}))
            path = {r: tuple(v) for r, v in roles["control"]}
            for k, r in path.items():
                idx = (
                    int(k) if k.isdigit() else (2 if key == "four" else 4 + (k == "b"))
                )
                self.assertTrue(all(r in banks[j] for j in roles["groups"][idx]))
            for at, blocks in roles["stages"]:
                for block in blocks:
                    self.assertEqual(len({path[k][: at + 1] for k in block}), 1)
            if key == "eight":
                turn = past(59, "interleaving")
                paths = {k: tuple(w) for k, w in turn["words"]}
                for k, idx in zip(
                    "vxyzcdl", turn["roles"] + turn["roles"][3:5], strict=True
                ):
                    self.assertTrue(all(paths[k] in banks[j] for j in idx))
                for t, groups in turn["checks"]:
                    marks = [{w[: t + 1] for x in g for w in banks[x]} for g in groups]
                    self.assertTrue(all(not a & b for a, b in combinations(marks, 2)))
                for t, groups in turn["stages"]:
                    for g in groups:
                        self.assertEqual(len({paths[k][: t + 1] for k in g}), 1)

    def test_cube(self):
        # Transform indicator masks to number of contained faces for every subset.
        n = 4
        N = 2**n
        W = [0] * (1 << N)
        for q in product([0, 1, 2], repeat=n):
            face = sum(
                1 << j
                for j in range(N)
                if all(x == 2 or j >> k & 1 == x for k, x in enumerate(q))
            )
            W[face] += 1
        for i in range(N):
            for j in range(len(W)):
                if j >> i & 1:
                    W[j] += W[j ^ (1 << i)]
        self.assertEqual(W[-1], 3**n)
        for m, c in enumerate(W):
            x = m.bit_count()
            self.assertLessEqual(c * (2 * N - x), 3**n * x)

    def test_prices(self):
        for k in (4, 8):
            for n in range(1, 11):
                a = n * (k - 1).bit_length()
                self.assertEqual(early(n, k, a), a)
                self.assertEqual(early(n, k, a + 1), n + (n > 1))
        w = past(59, "wildcards")
        T = past(59, "interleaving")
        self.assertEqual([x[0] for x in w["eight"]["limit"]], [121, 85])
        self.assertEqual([r[0] for r in T["table"] if r[-1] != r[-2]], [40, 48])
        expected = {29, 34, 37, 39, 41, 42}
        for n, c, q in w["four"]["price"]:
            self.assertEqual(c, 1 + int(n >= 44 or n in expected))
            t = 1 << (3**n - 1).bit_length()
            total = sum(
                comb(n, i) * max(-(-(2**i * 2**n) // t), -(-(3**i) // 2**n))
                for i in range(n + 1)
            )
            self.assertEqual(q, total)
            self.assertEqual(
                total, slots4(n, n + c, (3**n - 1).bit_length() + c, 2 * n + c)
            )
        self.assertEqual([v for _, v in w["eight"]["flex"]], [1, 1, 1, 2, 13])

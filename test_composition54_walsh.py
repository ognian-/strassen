"""Independent Walsh loss, transcript, five-word and price interval checks."""

from collections import Counter
from fractions import Fraction as F
from functools import cache
from itertools import combinations, product
from unittest import TestCase

from composition.fiftyfour.common import past


def census():
    for A, K in product(combinations(range(4), 2), combinations(range(8), 3)):
        u = sum(1 << j for j in A)
        w = u + 16 * sum(1 << j for j in K)
        g = {j // 2 for j in K}
        b = (u == 9 and not {0, 1} <= g) or (u == 6 and not {2, 3} <= g)
        yield w, int(b), sum(1 << j for j in g)


def fault(tree, root, w, m, secure, errors=True):
    counts = Counter()

    def go(i, u, v, b):
        j, x, y = tree[i]
        if j < 0:
            assert m >> x & 1
            counts[b, u, v] += 1
            return
        a, c = [x, y][:: 1 - 2 * (w >> j & 1)]
        go(a, u + int(j < 12), v + int(j >= 12), b)
        if errors and not b and (j < 12 or not secure):
            go(c, u + int(j < 12), v + int(j >= 12), 1)

    go(root, 0, 0, 0)
    return counts


class Walsh(TestCase):
    def test_controls(self):
        D = past(54, "hubfaces")
        M = past(54, "hubreads")
        self.assertEqual(len(D["rows"]), 336)
        self.assertEqual(sum(sum(n for _, n in L) for w, b, L in D["rows"]), 774144)
        self.assertEqual(
            sorted([w, b] for w, b, g in census()), [r[:2] for r in D["rows"]]
        )
        self.assertEqual(
            D["losses"], [[[0, 1, 0], 589824], [[0, 1, 1], 18432], [[1, -1, 1], 165888]]
        )
        for r in [F(3, 2), 2, F(15, 7), 5, 24]:
            W = [max(a + r * b for a, b in Q) for Q in zip(*D["vectors"])]
            self.assertEqual(W[5], min(W))
            self.assertEqual(W[5], r - 1)
            for (w, b, L), (i, t, m) in zip(D["rows"], M["masks"], strict=True):
                self.assertEqual((w, b), (i, t))
                T = [
                    max(a + r * j for a, j in C)
                    for C in zip(*(D["vectors"][q] for q, n in L))
                ]
                self.assertEqual(
                    [j for j, y in enumerate(T) if y == 0], [2, 6] if b else [5]
                )
                if r > 2:
                    self.assertEqual(
                        sum(1 << j for j, z in enumerate([5, 2, 6]) if T[z] <= 1), m
                    )

    def test_raw(self):
        M = past(54, "hubreads")
        for kind, bounds in [("exact", [6, 11]), ("two", [2, 5]), ("unit", [2, 5])]:
            for lie, (R, T, Q) in enumerate(M[kind]):
                self.assertEqual([k for k, a, n, c in R if a], [bounds[lie]])
                counts = Counter()
                for w, b, m in M["masks"]:
                    label = (
                        1 << b if kind == "exact" else m & (3 if kind == "two" else 7)
                    )
                    counts.update(fault(T, 0, w, label, False, lie))
                self.assertTrue(all(v == 0 for a, b, v in counts))
                self.assertEqual(
                    [[[a, b], n] for (a, b, _), n in sorted(counts.items())], Q[0]
                )

    def test_five(self):
        D = past(54, "fivecuts")
        self.assertEqual(len(D["catalog"]), 143)
        self.assertEqual(sum(t == 5 for k, t in D["catalog"]), 13)
        self.assertEqual(sum(n for j, L, Y in D["ties"] for h, n in L if h < 2), 2688)
        for mask, t in D["catalog"]:
            cuts = [q for i, q in enumerate(D["cuts"]) if mask >> i & 1]

            @cache
            def feasible(cost, depth, cuts=tuple(cuts)):
                if any(
                    all(cost[j] > 1 for j in block) for block in ((0, 1), (2, 3), (4,))
                ):
                    return True
                return depth and any(
                    all(
                        feasible(
                            tuple(
                                min(2, k + ((q >> j & 1) != v))
                                for j, k in enumerate(cost)
                            ),
                            depth - 1,
                        )
                        for v in (0, 1)
                    )
                    for q in cuts
                )

            self.assertTrue(feasible((0,) * 5, t))
            self.assertFalse(feasible((0,) * 5, t - 1))

    def test_fresh(self):
        H = past(54, "hubreads")
        G = {w: g for w, b, g in census()}
        for safe, key in enumerate(["dirtyor", "cleanor"]):
            for posted, data in enumerate((past(54, "silentor")[key], past(54, key))):
                for kind, D in data.items():
                    unit = kind == "unit"
                    for s, p, f, n, c, root, logs in D["records"]:
                        counts = Counter()
                        for w, b, m in H["masks"]:
                            if posted and (G[w] ^ s).bit_count() > 1:
                                continue
                            counts.update(
                                fault(
                                    D["nodes"],
                                    root,
                                    w + 4096 * G[w],
                                    m if unit else 1 << b,
                                    safe,
                                )
                            )
                        self.assertEqual({tuple(t): n for t, n in logs}, counts)
                        self.assertEqual(F(f), max(a + v * F(p) for _, a, v in counts))
                    prev = 0
                    hi = 5 if unit else 11
                    for l, r, a, b, L in D["segments"]:
                        l, r = F(l), F(r)
                        self.assertEqual(prev, l)
                        self.assertLess(l, r)
                        for u, v in product(range(hi + 1), range(5 if safe else 13)):
                            self.assertGreaterEqual(
                                ((a - u) + (b - v) * l) * ((a - u) + (b - v) * r), 0
                            )
                        if posted:
                            center = D["records"][L[14 if unit else 6]]
                            self.assertEqual(F(center[1]), (l + r) / 2)
                            self.assertEqual(F(center[2]), a + b * F(center[1]))
                        self.assertEqual(
                            [D["records"][j][0] for j in L],
                            list(range(1, 16)) if posted else [0],
                        )
                        for j in L:
                            for (_, x, y), _ in D["records"][j][-1]:
                                for t in (l, r):
                                    self.assertLessEqual(x + y * t, a + b * t)
                        prev = r
                    self.assertEqual(a + b * r, hi)

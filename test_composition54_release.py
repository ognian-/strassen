"""Independent checks for the exact release radius and arithmetic budgets."""

from itertools import combinations
from unittest import TestCase

from composition.fiftyfour._pivots import restore
from composition.fiftyfour.common import old, past


def cells(t):
    bits = set()
    for x, y, z in t:
        for i in range(9):
            if not (x >> i & 1):
                continue
            bits.symmetric_difference_update(
                (i, j, k)
                for j in range(9)
                for k in range(9)
                if y >> j & 1 and z >> k & 1
            )
    return bits


def too_few(X):
    # Explicit subset sums of at most five labels, with no row reduction.
    H = {0}
    for x in X:
        H |= {a ^ x for a in H}
    return 2 * len(H) < 1 << len(X)


def extra(A, missing, k):
    U = frozenset(A)
    while True:
        candidates = {a ^ b for a, b in combinations(U, 2)} - U
        useful = missing & candidates
        if not useful:
            break
        U |= useful
        missing = missing - useful
    if not missing:
        return True
    if not k:
        return False
    return any(extra(U | {c}, missing, k - 1) for c in candidates)


class Radius(TestCase):
    def test_radius(self):
        edges = 0
        T = past(52, "split")["types"]
        for (_, _, t, _), (d, k, example) in zip(
            T, past(54, "basiswalk")["distance"], strict=True
        ):
            X = [x for x, _, _ in t]
            self.assertEqual(d, 5)
            self.assertFalse(any(too_few(g) for g in combinations(X, 4)))
            self.assertTrue(too_few([X[i] for i in example]))
            edges += k
        self.assertEqual(
            edges,
            sum(
                k * n
                for k, n in [
                    (4, 27),
                    (6, 25),
                    (7, 18),
                    (8, 12),
                    (3, 12),
                    (10, 10),
                    (2, 10),
                    (1, 8),
                    (13, 6),
                    (11, 4),
                ]
            ),
        )

    def test_membership(self):
        p = past(54, "fivepairs")
        U = p["repairs"]
        self.assertEqual(len({tuple(map(tuple, t)) for t, *_ in U}), 48)
        goal = cells(p["control"][0])
        self.assertEqual(len(goal), 36)
        for t, (price, _), V in U:
            self.assertEqual(cells(t), goal)
            self.assertEqual(len(t), 15)
            self.assertTrue(all(len(J) == 5 for _, J in V))
            self.assertGreaterEqual(price[2], 34)
        self.assertEqual(sum(r[-1] for r in p["accept"]), 48)
        self.assertEqual(sum(v for k, v in p["survival"]), 976)

    def test_transitions(self):
        target = cells(past(54, "fivepairs")["control"][0])
        p = past(54, "pivotpaths")
        for f, g, i, R, H, L in p["routes"]:
            self.assertLess(f, g)
            self.assertEqual((min(L), max(L)), (15, 17))
            for y in H:
                self.assertEqual(cells(restore(y, R, i)), target)
            for k in range(1, len(H)):
                A = [
                    j
                    for j, (u, v) in enumerate(zip(H[k - 1], H[k], strict=True))
                    if u != v
                ]
                self.assertEqual(len(A), 3)
                a, b, c = A
                self.assertEqual(R[a] ^ R[b], R[c])
        self.assertEqual(len(p["windows"]), 66)

    def test_gates(self):
        # Exhaust the two-helper bound on the 34-cost winner directly.
        t = old("lift")["spaces"][1][-1]
        A = {1 << i for i in range(9)}
        self.assertEqual(sum(len(set(u) - A) for u in zip(*t)), 21)
        for col in list(zip(*t))[:2]:
            self.assertFalse(extra(A, set(col) - A, 2))
        D = past(54, "release")
        self.assertEqual(
            [x[2] for x in D["global"]],
            [[34, 27, 27], [35, 27, 27], [36, 28, 27], [37, 28, 27]],
        )
        self.assertEqual(sum(n for (a, b, c), n in D["gains"] if c > 0), 315)

    def test_flat_partition(self):
        p = past(54, "flats")
        self.assertEqual(sum(k for _, k in p["counts"]), 877632)
        self.assertEqual(sum(map(sum, p["missed"])), 4557 * 255)
        self.assertEqual(p["control"], [3, [5, 5, 5, 5, 4, 5, 5]])
        r = past(54, "release")
        self.assertEqual(sum(k for d, k in p["counts"] if d <= 1), r["size"][1])

import unittest
from collections import Counter

import numpy as np

from composition.fiftyfour._ringplans import small
from composition.fiftyseven import shellcorner as corner
from composition.fiftyseven import shellstep as step
from composition.fiftyseven import shelltwo as s
from composition.fortyseven.common import past


def walk(r):
    a = b = 0
    yield a, b
    for n in range(1, 2 * r + 2, 2):
        for x, y, m in ((1, 0, n), (0, 1, n), (-1, 0, n + 1), (0, -1, n + 1)):
            for _ in range(m):
                a += x
                b += y
                yield a, b


def verify(r, n, edges):
    k = 8 * r // n
    m = (k + 1) * n
    X = np.zeros((m, len(edges)), dtype=int)
    H = np.zeros((len(edges), m), dtype=int)
    for i, (b, a, z) in enumerate(edges):
        first = b * (k + 1)
        X[first + a, i] += 1
        X[first + z, i] += 1
        X[first, i] -= 1
        X[first + k, i] -= 1
        F = [(u, v) for c, u, v in edges if c == b]
        h = s.checkout(k, F, F.index((a, z)))
        H[i, first : first + k + 1] = [h >> j & 1 for j in range(k + 1)]
        sign = H[i] @ X[:, i]
        assert abs(sign) == 1
        H[i] *= sign
    assert np.count_nonzero(X, axis=0).max() <= 4
    for e in range(m):
        p = e - e % (k + 1)
        Y = H.copy()
        Y[:, p : p + k + 1] -= H[:, [e]]
        assert np.all(Y[:, e] == 0)
        assert np.count_nonzero(Y, axis=1).max() <= k // 2 + 1
        assert np.array_equal(
            np.delete(Y, e, axis=1) @ np.delete(X, e, axis=0), np.eye(len(edges))
        )


class Shell(unittest.TestCase):
    def test_change_in_chronology(self):
        for r in range(2, 15):
            initial = step.base(r)
            A = corner.turn(r)
            self.assertEqual(
                sum(initial[x] != A[x] for x in initial), 4 * (r - 1 + r * r // 4)
            )
            P = list(walk(2 * r + 2))
            D = {step.place(r, *p): x for p, x in A.items()}
            for i, (x, y) in enumerate(P[: (r + 1) ** 2 + 1]):
                F = [(u, v) for u, v in P[i + 1 :] if max(abs(x - u), abs(y - v)) == r]
                if i < (r + 1) ** 2:
                    self.assertEqual(len(F), len({D[t] for t in F}))
                    self.assertEqual(len(F) == 8 * r, i < r * r)
                else:
                    d = Counter(D[t] for t in F if t in D)
                    self.assertGreater(max(d.values()), 1)

    def test_physical_deletions(self):
        for rec in past(57, "shelltwo") + past(57, "shellfive"):
            r, n = rec["r"], rec["banks"]
            states, _ = s.universe(r)
            choices = s.labels(8 * r // n, n)
            D = {p: choices[i] for p, i in zip(states, rec["slots"], strict=True)}
            P = list(walk(2 * r + 3))
            for i in [0, 1, r * r - 1, r * r, (r + 1) ** 2, 7 * r * r, 9 * r * r]:
                x, y = P[i]
                F = [
                    D[s.key(r, u, v)]
                    for u, v in P[i + 1 :]
                    if max(abs(u - x), abs(v - y)) == r
                ]
                verify(r, n, F)

    def test_two_small_jumps(self):
        for r in (1, 2):
            P = list(walk(9))
            for i, (x, y) in enumerate(P[:120]):
                F = [
                    small(r, a, b)
                    for a, b in P[i + 1 :]
                    if max(abs(a - x), abs(b - y)) == r
                ]
                self.assertEqual(len(F), len(set(F)))
                if i in (0, r * r, 113):
                    for n in (1, 2):
                        k = 8 * r // n
                        verify(r, n, [(z // k, z % k, z % k + 1) for z in F])

    def test_invalid_forest(self):
        with self.assertRaises(AssertionError):
            s.checkout(4, ((0, 1), (1, 2), (2, 3), (0, 3)), 0)
        with self.assertRaises(AssertionError):
            s.checkout(4, ((0, 1), (1, 4), (2, 3)), 2)

"""Independent arithmetic controls for the moving-root and germ predictions."""

from fractions import Fraction as Q
from itertools import combinations
from math import gcd, prod
from unittest import TestCase

from composition.sixtyone.calibrations import old


def det(A):
    B = [list(row) for row in A]
    d = 1
    n = len(B)
    for i in range(n - 1):
        for j in range(i, n):
            if B[j][i]:
                break
        else:
            return 0
        B[i], B[j] = B[j], B[i]
        for j in range(i + 1, n):
            for k in range(i + 1, n):
                z = B[i][i] * B[j][k] - B[j][i] * B[i][k]
                assert z % d == 0
                B[j][k] = z // d
        d = B[i][i]
    return abs(B[-1][-1])


class Ruler(TestCase):
    def test_roots(self):
        D = old(62, "ruler")["quartic"]
        self.assertEqual(D["counts"], [[0, 160, 0], [1, 160, 160], [2, 10, 10]])
        for R, W, L, k, t in D["sample"]:
            for j in range(3):
                x = sum(
                    Q(h * r**j, prod(r - a for a in R if a != r))
                    for r, h in zip(R, W, strict=True)
                )
                self.assertEqual(x * Q(3**8, 6 * 9 * 18**3), Q(j == 1, 48))
            self.assertEqual(len([r for r in R if r > 0 and -r in R]), t)
            m = [Q(q) for q in L]
            F = [1]
            for r in R:
                F = [f - r * g for f, g in zip([0, *F], [*F, 0], strict=True)]
            self.assertEqual(
                [
                    sum(v * z for v, z in zip(F, m[i : i + 5], strict=True))
                    for i in range(3)
                ],
                [0, 1, 0],
            )
            self.assertEqual(int(k), 580 if not t else 0)

    def test_degree_seven(self):
        L = old(62, "ruler")["planes"]
        for j, S in L:
            self.assertEqual([i for i in range(3) if max(i + j, 7 - i - j) <= 5], S)
            self.assertEqual(47 + len(S), [48, 49, 50, 50, 49, 48][j])
            left = [a for a in range(3) if a not in S]
            # In dimension at most two, all remaining products appear separately.
            pairs = [a + b for a in left for b in left if b >= a]
            self.assertEqual(len(pairs), len(set(pairs)))
            self.assertEqual(1 + len(left), [3, 2, 1, 1, 2, 3][j])

    def test_erasures(self):
        D = old(62, "ruler")
        # Test all maximal minors of the actual sensor matrices, without a prime bound.
        actual = []
        for cases, L in zip(((3, 4), (3,), (4,)), D["orientations"], strict=True):
            for row in L:
                actual.append(row and row[0])
                if row is None:
                    continue
                for c in cases:
                    M = []
                    for i, p in enumerate(row[1:]):
                        for j in range(6):
                            if not p >> j & 1:
                                continue
                            v = [0] * 6
                            a, b = D["rows"][c][j // 2]
                            v[2 * i : 2 * i + 2] = [a, b] if not j % 2 else [b, a]
                            M.append([x - v[-1] for x in v[:-1]])
                    self.assertEqual(len(M), row[0])
                    checks = [0] * len(M)
                    for J in combinations(range(len(M)), 5):
                        z = det([M[i] for i in J])
                        for i, t in enumerate(checks):
                            if i not in J:
                                checks[i] = gcd(z, t)
                    self.assertEqual(checks, [1] * len(M))
        self.assertEqual(actual, [None, 12, None, 12, 9, 8])
        for a, b in D["rows"][3][:2]:
            self.assertEqual((a - b) % 3, 0)

    def test_index(self):
        A = []
        for i, j in combinations(range(4), 2):
            A.append([int(k in (i, j)) for k in range(4)])
        V = list(zip(*A, strict=True))
        for a, b in ((1, 2), (2, 2), (2, 3), (4, 6)):
            # An integral coordinate has two rotated copies weighted by a,b.
            B = [[gcd(a, b) * int(i == j) for j in range(6)] for i in range(6)]
            X = [[x - z[-1] for x in z[:-1]] for z in [*B, *V]]
            self.assertEqual(gcd(*(det(J) for J in combinations(X, 5))), gcd(a, b) ** 2)

"""Restrict a rank-four signed response to the three physical planes."""

from .clocks import f, split, witness, rank
from .common import get
from itertools import combinations
from fractions import Fraction as F


def kernel(A):
    A = [list(map(F, r)) for r in A]
    piv = []
    n = len(A[0])
    for i in range(n):
        k = len(piv)
        j = next((j for j in range(k, len(A)) if A[j][i]), None)
        if j is None:
            continue
        A[j], A[k] = A[k], A[j]
        piv.append(i)
        A[k] = [x / A[k][i] for x in A[k]]
        for j, r in enumerate(A):
            if k != j and r[i]:
                A[j] = [x - r[i] * y for x, y in zip(r, A[k])]
    for i in range(n):
        if i not in piv:
            v = [F(j == i) for j in range(n)]
            for j, r in zip(piv, A):
                v[j] = -r[i]
            yield v


def run(times, inputs):
    planes = [v["plane"] for v in f.get("fox", f.XXV)["planes"]]
    ws = [witness(), split(0, 1), split(1, 3)]

    def dot(u, v):
        return sum(x * y for x, y in zip(u, v))

    def form(M, x, y):
        return dot(x, [dot(r, y) for r in M])

    out = []
    for i, _, G in get("clocks"):
        for j, row in enumerate(G):
            x, y, z = row[3][1]
            if not x * y * z:
                continue
            u, a, w, b, q = ws[j]
            A = [
                sum(u[h] * a[k] for h, k in {(r - 1, s - 1), (s - 1, r - 1)})
                for r, s in f.x.f.MONOMIALS
            ]
            vec = [
                x * v + y * (t - v) + z * h
                for v, t, h in zip(A, q, ws[(j + 1) % 3][-1])
            ]
            M = [[0] * 6 for k in range(6)]
            for (r, s), v in zip(f.x.f.MONOMIALS, vec):
                M[r - 1][s - 1] = M[s - 1][r - 1] = v * (1 + (r == s))
            N = list(kernel(M))
            lines = []
            for P in planes:
                V = list(kernel([[dot(c, v) for v in P] for c in N]))
                lines.append([[dot(coeff, h) for h in zip(*P)] for coeff in V])
            trials = []
            if rank(vec) == 4:
                for k, other in combinations(range(3), 2):
                    a, b = lines[k], lines[other]
                    if len(a) == len(b) == 1:
                        H = list(kernel([a[0], b[0]]))
                        trials.append(
                            [
                                k,
                                other,
                                all(not form(M, c, d) for c in H for d in H),
                                all(min(v) > 0 or max(v) < 0 for v in [a[0], b[0]]),
                            ]
                        )
            out.append([i, j, rank(vec), list(map(len, lines)), trials])
    return out

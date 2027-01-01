"""Conditional suffix quotes at the actual raw Pascal positions."""

from bisect import bisect_right
from functools import cache
from itertools import accumulate, pairwise

from ..fiftysix.missbranch import SHIFT
from ..sixtyone.calibrationsorder import address, decode, look, old, sample
from ._write import emit

T = (0, 1, 2, 4, 8, 16, 32, 64, 256, 1024, 4065, 4096)


@cache
def kernel(q, k):
    # Distribution of raw displacement before the first uniform reset.
    U = [1]
    n = 1 << (5 * k)
    j = 2 * k
    R = [0] * (9 * k + 1)
    for t in range(k):
        for i, v in enumerate(U):
            R[j + i] += v << (5 * (k - t))
        V = [0] * (len(U) + 9)
        for i, v in enumerate(U):
            for h in SHIFT:
                V[i + 2 + h] += v * q
        U = V
        j -= 2
    return list(accumulate(R, initial=0)), n


def trials(H, j, q, D, W):
    n = len(H)
    N = sum(H)
    assert D == 32 * N * N and N > 9 * 256
    B = list(accumulate(H, initial=0))

    def ix(x):
        return bisect_right(B, x % N) - 1

    trees = [(decode(w[2]), decode(w[3])) for w in W]

    def cost(i, r, c):
        if i == r:
            return 0
        A, Z = trees[c]
        return 32 * look(i, r, A if r < i else Z) + 2 * look(
            i, r, A if r < i else Z, True
        )

    P = sorted(range(5), key=lambda c: (W[c][6], c))
    C = [[[cost(i, r, c) for c in range(5)] for r in range(n)] for i in range(n)]
    M = max(t for row in C for v in row for t in v)
    cond = sorted({(x - d) % N for x in B for d in SHIFT})
    R = []
    for x in cond:
        A = C[ix(x)]
        R.append(
            [
                N
                * (
                    (32 - 7 * q) * sum(h * v[c] for h, v in zip(H, A, strict=True))
                    + q * N * sum(A[ix(x + d)][c] for d in SHIFT)
                )
                - w[0]
                for c, w in enumerate(W)
            ]
        )
    assert all(
        not sum(
            r[c] * (b - a) for r, (a, b) in zip(R, pairwise([*cond, N]), strict=True)
        )
        for c in range(5)
    )

    def adjust(x, left, prior):
        k = min(left, 256)
        tab, d = kernel(q, k)
        l = x - 2 * k
        end = x + 7 * k + 1
        z = [v * d for v in prior]
        j = bisect_right(cond, l % N) - 1
        s = l
        while s < end:
            r = min(end, s + (cond[(j + 1) % len(cond)] - s) % N)
            w = tab[r - l] - tab[s - l]
            for c, v in enumerate(R[j]):
                z[c] += w * v
            s = r
            j = (j + 1) % len(cond)
        # 2x tail in units D*d
        tol = 16 * D * M * (7 * q) ** k if k < left else 0
        return z, tol

    result = []
    for seed in (59311, 56311):
        x, row = sample(seed, j, N, q)
        v = [x, *row]
        s = [0] * 5
        choices = []
        for t in range(4097):
            if t:
                for c, p in enumerate(C[ix(v[t - 1])][ix(v[t])]):
                    s[c] += p
            if t not in T:
                continue
            base = [(4096 - t) * w[0] + D * (s[c] + 32 * w[5]) for c, w in enumerate(W)]
            y, tol = adjust(v[t], 4096 - t, base)
            step = []
            for size in (2, 5):
                p = P[:size]
                a = min(p, key=base.__getitem__)
                b = min(p, key=y.__getitem__)
                others = [i for i in p if i != b and y[i] <= y[b] + tol]
                # If only identical charges tie, all choices save the same.
                assert not tol or all(W[i][9] == W[b][9] for i in others)
                step.append((W[P[0]][9] - W[b][9], W[a][9] - W[b][9], int(a != b)))
            choices.append(step)
        result.append(choices)
    return result


def run():
    data = []
    sets = [H for j in range(len(old(56, "missbranch"))) for H in address(j)]
    for i, q, (n, D, j, v, t, W) in old(60, "calibrationsrotate"):
        data.append(trials(sets[i], j, q, D, W))
    sample.cache_clear()

    def summary(k, m, t):
        vals = [x[k][t][m] for x in data]
        fee = (32, 96)[m]
        return [
            sum(a - fee for a, b, c in vals),
            sum(a > fee for a, b, c in vals),
            sum(b for a, b, c in vals),
            sum(c for a, b, c in vals),
        ]

    return [
        [T[t], *[summary(k, m, t) for k in range(2) for m in range(2)]]
        for t in range(len(T))
    ]


if __name__ == "__main__":
    emit(run)

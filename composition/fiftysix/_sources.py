"""Labeled deletion codes at tight capacity by marking the source components."""

from collections import Counter
from math import comb


def dead(n):
    # Occupied sites outside a nonempty mask of free sites.
    counts = Counter({(0, 0): 1})
    for i in range(n):
        tmp = Counter()
        for (t, s), v in counts.items():
            tmp[0, s] += v
            tmp[t + 1, max(t + 1, s)] += v
        counts = tmp
    return int(n >= 3) + sum(
        v * sum(comb(n, k) for k in range(2, s + 2))
        for (_, s), v in counts.items()
        if s < n
    )


def count(limit):
    """Integer exponential generating functions marked by numbers of closed cuts."""
    P = [Counter({(1, 1): 1})]
    U = [1]
    L = []
    R = []
    M = []
    A = [0]
    # W = L A - W M A, V = xy + W R
    W = [Counter()]
    T = []
    powers = [[1] for _ in range(limit)]
    answer = []

    def convolve(out, a, b, sign, n):
        for i, (l, r) in enumerate(zip(a[: n + 1], b[n::-1], strict=True)):
            scale = sign * comb(n, i)
            for (p, q), u in l.items():
                for (s, t), v in r.items():
                    out[p + s, q + t] += scale * u * v

    for n in range(1, limit + 1):
        for B, first, last in ((L, True, False), (R, False, True), (M, False, False)):
            H = Counter()
            for (p, q), w in P[n - 1].items():
                for i in [p] if first else range(1, p + 1):
                    for j in [q] if last else range(1, q + 1):
                        H[i, j] += w
            B.append(H)
        tmp = L[-1].copy()
        convolve(tmp, W, M, -1, n - 1)
        T.append(tmp)
        if n > 1:
            powers[0].append(0)
            for j in range(1, limit):
                powers[j].append(
                    sum(
                        comb(n - 1, i) * U[i] * powers[j - 1][n - 1 - i]
                        for i in range(n)
                    )
                )
        A.append(sum(comb(n, j) * powers[j - 1][n - j] for j in range(1, n + 1)))
        Y = Counter()
        for i, t in enumerate(T):
            for k, v in t.items():
                Y[k] += comb(n, i) * v * A[n - i]
        W.append(Y)
        R.append(Counter())
        p = Counter()
        convolve(p, W, R, 1, n)
        R.pop()
        assert min(p.values()) >= 0
        P.append(+p)
        U.append(sum(p.values()))
        d = dead(n)
        answer.append([n, p[n + 1, n + 1], p[2, 2], U[-1], d, d + U[-1]])
    return answer

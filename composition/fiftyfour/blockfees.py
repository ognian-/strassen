"""Exact address trees and switching fees on the frozen layouts."""

from bisect import bisect_right
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import accumulate

from ..fortyseven.common import get
from .passages import traces


def alphabetic(H):
    """Minimum weighted path length with comparisons only at block starts."""
    W = list(accumulate(H, initial=0))
    n = len(H)
    cuts = {}
    V = {(i, i + 1): 0 for i in range(n)}
    for d in range(2, n + 1):
        for i in range(n - d + 1):
            j = i + d
            a, b = min((V[i, k] + V[k, j], k) for k in range(i + 1, j))
            V[i, j] = a + W[j] - W[i]
            cuts[i, j] = b

    def tree(i, j):
        if j == i + 1:
            return [i]
        k = cuts[i, j]
        return [k, tree(i, k), tree(k, j)]

    return V[0, n], tree(0, n)


def legs(S, T, i):
    q = 0
    while len(T) > 1:
        q += 1
        T = T[1 + (i >= S[T[0]])]
    j = T[0]
    assert S[j] <= i < S[j + 1]
    return q


def desc(H, orders):
    S = list(accumulate(H, initial=0))
    n = S[-1]
    v, T = alphabetic(H)
    assert sum(legs(S, T, i) for i in range(n)) == v

    @cache
    def near(Y):
        weights = list(H)
        for j in Y:
            weights[j] += n
        assert sum(weights) == 8 * n
        return alphabetic(weights)

    def local(q):
        return tuple(
            sorted(bisect_right(S, (q + j) % n) - 1 for j in [-2, -1, 0, 1, 1, 2, 7])
        )

    hist = Counter(local(q) for q in range(n))
    # Uniform stationarity. Every shift preserves the uniform law and so
    # does the independent refresh. This is a lower bound with free context.
    mean = sum(f * near(Y)[0] for Y, f in hist.items())
    assert mean <= 8 * n * v

    def trace(A):
        fixed = first = warm = stays = flips = 0
        for t, i in enumerate(A):
            q = legs(S, T, i)
            fixed += q
            if t == 0:
                first += q
                warm += q
                continue
            u = A[t - 1]
            j = bisect_right(S, u) - 1
            r = bisect_right(S, i) - 1
            # One bound may be automatic. On a miss use the original tree.
            # The only extra private data are the previous block number.
            first += int(j != 0) + int(j + 1 < len(S) - 1 and i >= S[j])
            if r != j:
                first += q
            stays += r == j
            flips += (j ^ r).bit_count()
            warm += legs(S, near(local(u))[1], i)
        return [fixed, first, warm, stays, flips]

    return [v, T, mean, len(hist), [trace(L) for L in orders]]


def envelope(rows):
    # All closed optimal intervals, including costs tied only at one point.
    result = []
    for name, b, w in rows:
        L = Fraction(0)
        U = None
        for j, c, v in rows:
            if w == v:
                if c < b:
                    U = -1
                    break
                continue
            t = Fraction(c - b, w - v)
            if w < v:
                L = max(L, t)
            else:
                U = t if U is None else min(U, t)
        if U is None or U >= L:
            result.append([name, str(L), None if U is None else str(U)])
    return sorted(result, key=lambda r: Fraction(r[1]))


def run(times, inputs):
    S = get("passages", inputs)
    trees = []
    count = []
    for p, key in enumerate(("twosizes", "twotariffs")):
        R = []
        for j, (n, m, N, info, A, B) in enumerate(get(key, inputs)):
            Q = traces(n, m, j, [(0, 0, False)] * N)
            H = tuple(x[0] for x in B[3])
            assert A[0] == A[1] and B[0] != B[1]
            T = desc(H, Q[4:])
            fee = S["streams"][j][-1][2 + 4 * p][-1][2][8]
            assert N <= T[0] <= fee
            # Any nontrivial comparison tree owes one visit per request,
            # even if a different plan won the two-length optimization.
            assert A[2] - info[0] < N
            R.append(
                [
                    n,
                    m,
                    N,
                    fee,
                    A[2] - B[2],
                    A[2] - info[0],
                    (len(H) - 1).bit_length(),
                    T,
                ]
            )
        trees.append(R)
        count.append(
            [
                sum(x[3] for x in R),
                sum(x[7][0] for x in R),
                [[sum(v) for v in zip(*(x[7][4][i] for x in R))] for i in range(3)],
            ]
        )
    intervals = []
    for i in (0, 2, 4, 5, 6):
        rates = [[name, b, y[3] + a[i][6]] for name, b, y, a in S["totals"]]
        # At a unit word price add a separate per-comparison fee.
        V = [
            [name, b + w, r[-1][i][8]]
            for (name, b, w), r in zip(rates, S["totals"], strict=True)
        ]
        intervals.append([i, rates, envelope(rates), envelope(V)])
    return {"streams": trees, "totals": count, "switch": intervals}

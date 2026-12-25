"""Entropy obstruction for arbitrary fixed fourth positional derivatives."""

from math import comb, prod

from .jetspan import upper


def determinant(A):
    a = 1
    while len(A) > 1:
        v = A[0][0]
        assert v > 0
        A = [[(x * v - r[0] * y) // a for x, y in zip(r[1:], A[0][1:])] for r in A[1:]]
        a = v
    return A[0][0]


def matrix(n, P):
    names = sorted({i for J in P for i in J})
    X = {0: [i % 2 for i in range(1, n)], -1: [1 - i % 2 for i in range(1, n)]}
    X.update({j: [comb(i, j) for i in range(1, n)] for j in names})
    G = {}
    for i, L in X.items():
        for j, R in X.items():
            if j <= i:
                G[i, j] = G[j, i] = 3 * sum(x * y for x, y in zip(L, R)) + (i == j)
    return G


def check(n, P):
    G = matrix(n, P)

    def bound(J):
        I = (-1, 0, *J)
        return determinant([[G[i, j] for j in I] for i in I])

    def counts(J):
        return (n // 2 + 1) * ((n - 1) // 2 + 1) * prod(1 + comb(n, j + 1) for j in J)

    data = [(bound(J), J) for J in P]
    d, b = max(data)
    alone = max((prod(G[i, i] for i in (-1, 0, *J)), J) for J in P)
    size = max((counts(J), J) for J in P)
    return [
        n,
        b,
        d,
        sum(57**6 * x >= 40**6 * 4 ** (n - 1) for x, J in data),
        alone[1],
        alone[0],
        size[1],
        size[0],
    ]


def run(times, inputs):
    P = upper()[1][4]
    out = [check(n, P) for n in (627, 628)]
    assert [r[3] for r in out] == [1, 0]
    return out

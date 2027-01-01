"""LXV. Sharp simple normals and a conflict code for several marked pentagons."""

from collections import Counter
from itertools import combinations, product
from math import prod

from ..sixtyfour.calibrationsorders import matrices
from ._write import emit


def terms():
    a, b, p, n = (1, 0), (0, 1), (1, 1), (1, -1)
    terms = [
        [(-1, "aabn"), (1, "bban"), (1, "bppb"), (1, "pbpb"), (1, "ppba")],
        [(-1, "aabb"), (-1, "bbaa"), (1, "bbpp"), (1, "ppbb"), (1, "pppp")],
        [(-1, "bbba"), (-1, "aabn"), (-1, "aban"), (-1, "baan"), (-1, "pppb")],
    ]
    table = dict(zip("abpn", [a, b, p, n], strict=True))

    def tensor(W):
        return [prod(W[k][i >> k & 1] for k in range(4)) for i in range(16)]

    A = [[1, 0, 1, 1, 2][j.bit_count()] for j in range(16)]
    B = [[0, 1, 1, 2, 3][j.bit_count()] for j in range(16)]
    C = [int(not j) for j in range(16)]
    X = [A, B, [x - y for x, y in zip(A, B, strict=True)]]
    for W, T, s in zip(terms, X, [-1, 1, -1], strict=True):
        assert [x + s * y for x, y in zip(T, C, strict=True)] == [
            sum(t * tensor([table[j] for j in w])[i] for t, w in W) for i in range(16)
        ]

    def bits(v):
        return sum((x % 2) << i for i, x in enumerate(v))

    dyads = [0, *[bits(tensor(w)) for w in product((a, b, p), repeat=4)]]
    pairs = {i ^ j for i, j in product(dyads, repeat=2)}
    controls = [bits(U) ^ v for U in X for v in (0, 1)]
    for target in controls:
        assert all((target ^ q) not in pairs for q in pairs)
    return [terms, controls, len(pairs)]


def plans():
    V = [word for m, word in matrices()]
    count = {}

    def largest(S):
        if S not in count:
            count[S] = max(Counter("".join(w[j] for j in S) for w in V).values())
        return count[S]

    lines = [
        {i for i in range(25) if f(i) == j}
        for f in (lambda i: i // 5, lambda i: i % 5)
        for j in range(5)
    ]

    def reduced(S):
        return [tuple(i for i in S if i not in w) for w in lines]

    hist = Counter()
    for U in combinations(range(1, 25), 3):
        S = (0, *U)
        hist[prod(largest(x) for x in reduced(S))] += 1
    assert min(hist) == 256
    S = (0, 6, 12, 18)
    assert largest(S) == 1
    edges = [
        (i, j)
        for i, j in combinations(range(20), 2)
        if any(all(V[i][r] == V[j][r] for r in x) for x in reduced(S))
    ]
    C = [None] * 20
    for i in range(20):
        if C[i] is not None:
            continue
        C[i] = 0
        stack = [i]
        while stack:
            a = stack.pop()
            for u, v in edges:
                if a not in (u, v):
                    continue
                b = u + v - a
                if C[b] is None:
                    C[b] = 1 - C[a]
                    stack.append(b)
                assert C[b] != C[a]
    return [sorted(hist.items()), S, V, edges, C]


def run():
    return {"terms": terms(), "marks": plans()}


if __name__ == "__main__":
    emit(run)

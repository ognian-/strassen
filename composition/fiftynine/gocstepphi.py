"""Postprocessing a golden client with a fixed set of coefficient branches."""

from itertools import combinations, product
from math import prod

from ..fiftyseven.choicesbase import normalized
from .gocstep import basis
from .pentagon import H, R, S, legs

A = (1, 0)
B = (0, 1)
P = (1, 1)
N = (1, -1)
quartic = ((2, A, A, A, A), (-1, P, P, P, P), (1, N, N, N, N), (-2, B, B, B, B))
integer = (
    (1, A, A, N, A),
    (1, B, B, A, A),
    (1, P, P, B, A),
    (-1, A, A, A, B),
    (1, B, B, B, B),
    (1, P, P, P, B),
)
indices = tuple(product((0, 1), repeat=4))


def array(T):
    return [
        sum(c * prod(q[i] for i, q in zip(z, t, strict=True)) for c, *t in T)
        for z in indices
    ]


def triples():
    F = list(product((1, 2, 3), repeat=3))
    L = [
        sum(
            1 << j
            for j in range(8)
            if all(x >> ((j >> t) & 1) & 1 for t, x in enumerate(v))
        )
        for v in F
    ]
    want = [
        sum(int((j.bit_count() + r) % 3 != 1) << j for j in range(8)) for r in range(3)
    ]
    choices = [
        [(i, j, k) for i, j, k in combinations(range(27), 3) if L[i] ^ L[j] ^ L[k] == v]
        for v in want
    ]
    assert all(len(q) == 3 for q in choices)
    assert sorted(x for h in choices for u in h for x in u) == list(range(27))
    return choices


def operator():
    U, V = legs(R)
    X, Y = legs(S)

    def maps(a, b):
        for i, j in product(range(7), repeat=2):
            rows = []
            for l, (u, v) in enumerate(zip(a[i], b[j], strict=True)):
                if u and v:
                    rows.append((l, [x * y for x in u.pair() for y in v.pair()]))
            if rows:
                yield i, j, rows

    T = {}
    for (i, j, L), (k, h, M) in product(maps(U, V), maps(X, Y)):
        row = [0] * 16
        for r, v in L:
            for s, z in M:
                m = H(r, s)
                for a, x in enumerate(v):
                    if x:
                        for b, y in enumerate(z):
                            row[a * 4 + b] += m * x * y
        if any(row):
            T[i, j, k, h] = tuple(row)
    return T


def run(times=None, inputs=None):
    W = operator()
    T = array(integer)
    F = array(quartic)
    assert T == [(1, 0, 1, 1, 2)[sum(z)] for z in indices]
    assert F == [2 * (1, -1, 0, -1, -1)[sum(z)] for z in indices]

    def errors(M, c):
        diff = []
        for i, j, k, h in product(range(7), repeat=4):
            value = sum(
                x * y for x, y in zip(M, W.get((i, j, k, h), (0,) * 16), strict=True)
            )
            if value != c * int(i == j and k == h):
                diff.append([i, j, k, h, value])
        return [len(diff), diff[:1]]

    assert errors(T, 5)[0] == errors(F, 10)[0] == 0
    controls = []
    for A, c in ((integer, 5), (quartic, 10)):
        for j in range(len(A)):
            test = errors(array(A[:j] + A[j + 1 :]), c)
            controls.append([len(A), j, test])
    idx = list(W)
    M, I = basis(list(W.values()))
    return normalized(
        {
            "mod2": triples(),
            "matrix": [len(W), len(M), [idx[q] for q in I]],
            "rational": quartic,
            "whole": integer,
            "controls": controls,
        }
    )

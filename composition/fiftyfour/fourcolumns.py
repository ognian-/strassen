"""Enumerate permissible bases and their duals independently on each of four types."""

from itertools import combinations
from subprocess import check_output

import numpy as np

from ..fortyseven.common import get
from ._paired import canonical, groups
from ._prioritysets import build
from .ternary import normal_column

C = (0, 1, 2, 3)


def setup(C0, X, Y):
    # This also applies when X,Y are inverses only modulo four.
    for s, k in groups(C0).items():
        if len(k) < 2:
            continue
        W = np.column_stack([C0[i][2] for i in k])
        B = np.array([C0[i][1] for i in k])
        for j in (4, 12):
            W[j : j + 4] = X @ W[j : j + 4]
            B[:, j : j + 4] = B[:, j : j + 4] @ Y
        yield s, W, B


def form(A):
    return tuple(sorted({tuple(normal_column(x).tolist()) for x in A if x.any()}))


def signatures(F):
    E = canonical(C)
    return [
        [(s, (form(W), form(B.T))) for s, W, B in setup(E, np.array(x), np.array(y))]
        for i, e, x, y in F
    ]


def bound(A):
    """Check that the restricted output coordinates control each coefficient by two."""
    n = len(A[0])

    def pair(i, j):
        L = [(a[i], a[j]) for a in A if all(a[k] == 0 or k in (i, j) for k in range(n))]
        return any(abs(x * v - y * u) == 1 for (x, y), (u, v) in combinations(L, 2))

    assert n in (2, 4) and all(abs(x) <= 1 for row in A for x in row)
    assert any(
        all(pair(*p) for p in P)
        for P in (
            [[(0, 1)]]
            if n == 2
            else [[(0, i), tuple(sorted({1, 2, 3} - {i}))] for i in (1, 2, 3)]
        )
    )


def question(t):
    a, b = t
    bound(a)
    bound(b)
    return " ".join(map(str, [len(a[0]), len(a), *sum(a, ()), len(b), *sum(b, ())]))


def indices(ids):
    return {
        sum(x << (4 * (len(t) - i - 1)) for i, x in enumerate(t)): j
        for j, t in enumerate(ids)
    }


def decode(ids, line):
    it = iter(map(int, line.split()))
    n, m = next(it), next(it)
    A, B, C1 = [sum(1 << ids[next(it)] for _ in range(next(it))) for k in range(3)]
    assert not list(it)
    assert m == n and A == B and A & C1 == A and A
    return [n, hex(A), hex(C1)]


def run(times, inputs):
    S = get("fourbases", inputs)
    Q = signatures(S["frames"])
    tags = sorted({A for row in Q for _, A in row})
    ids = {A: i for i, A in enumerate(tags)}
    with build("fourcolumns") as exe:
        out = check_output([exe], input="\n".join(map(question, tags)), text=True)
    names = {2: indices(list(combinations((1, 2, 3), 2))), 4: indices(S["binary"])}
    H = [
        decode(names[len(t[0][0])], a)
        for t, a in zip(tags, out.splitlines(), strict=True)
    ]
    return {
        "signatures": tags,
        "rows": H,
        "choices": [[[s, ids[t]] for s, t in row] for row in Q],
    }

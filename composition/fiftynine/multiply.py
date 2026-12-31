"""Learn an externally transported octonion table with a Pascal action meter."""

from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, permutations, product
from math import gcd

import numpy as np

from ..lvi_pilot.transport import E as OE
from ..lvi_pilot.transport import mul as om
from .detune import truncate

E = np.eye(8, dtype=np.int64)
M = np.array([[om(x, y) for y in OE] for x in OE], dtype=np.int64)
LEFT = M.transpose(0, 2, 1)
BASE = [(E[i], E[i + 1]) for i in [1, 3, 5]]
LAST = E[1] + E[3] + E[5]


def probes(ratios=(1, 2, 3, 1)):
    return BASE + [
        (LAST, sum(k * E[i] for k, i in zip(ratios, (2, 4, 6, 7), strict=True)))
    ]


def signed():
    F = M[1:, 1:, 1:]
    names = {}
    for p in permutations(range(7)):
        k = frozenset(tuple(sorted(p[i] for i in ix)) for ix in TRIPLES)
        if k not in names:
            P = np.eye(7, dtype=np.int64)[list(p)].T
            names[k] = np.einsum("ax,by,cz,xyz->abc", P, P, P, F, optimize=True)
    flips = np.array(list(product([-1, 1], repeat=7)), np.int64)
    G = np.einsum(
        "ui,uj,uk,nijk->nuijk", flips, flips, flips, np.stack(list(names.values()))
    )
    assert len(names) == 30
    tables = np.unique(G.reshape(-1, 343), axis=0).reshape(-1, 7, 7, 7)
    assert len(tables) == 480
    return tables


TRIPLES = [p for p in combinations(range(7), 3) if M[tuple(i + 1 for i in p)]]


def catalogue(boards):
    def collect(pairs):
        keys = []
        for a, b in pairs:
            keys.append(np.einsum("i,j,nijk->nk", a[1:], b[1:], boards))
        return np.concatenate(keys, axis=1)

    def bins(p):
        u, t = np.unique(collect(p), axis=0, return_counts=True)
        return [len(u), sorted(Counter(map(int, t)).items())]

    cases = [(1, 2, 3, 1), (1, 2, 3, 0), (1, 1, 1, 1), (1, 1, 2, 1)]
    named = {str(c): bins(probes(c)) for c in cases}
    assert named[str(cases[0])][0] == len(boards)
    assert all(named[str(c)][0] < len(boards) for c in cases[1:3])
    return {
        "prefix": [bins(BASE[:k]) for k in range(1, 4)],
        "end": named,
        "omit": [bins([v for j, v in enumerate(probes()) if i != j]) for i in range(4)],
    }


def spun(s, sign):
    v = np.array(s, dtype=np.int64)
    F = np.einsum("kr,ijr->ijk", LEFT @ v, np.einsum("ijk,nk->inj", LEFT, LEFT @ v))
    F[1:, 1:, 1:] *= sign
    return F


def left(a):
    return sum(int(z) * A for z, A in zip(a, LEFT, strict=True))


def nullity(rows):
    basis = {}
    for row in rows:
        a = list(map(int, row))
        for j in sorted(basis):
            if a[j]:
                c = basis[j]
                a = [c[j] * x - a[j] * y for x, y in zip(a, c, strict=True)]
                g = gcd(*a)
                if g > 1:
                    a = [x // g for x in a]
        if any(a):
            k = next(k for k, t in enumerate(a) if t)
            basis[k] = a
            if len(basis) == 8:
                break
    return 8 - len(basis)


def fixed(A):
    d = int(A[0, 0, 0])
    rows = [[], []]
    for a, b in probes():
        c = np.einsum("i,j,ijk->k", a, b, A)
        assert not c[0] and int(c @ c) == int(a @ a) * int(b @ b) * d * d
        for slot, h in enumerate((1, -1)):
            rows[slot].extend(d * (left(a) @ left(b)) - h * left(c))
    return [nullity(T) for T in rows]


def vec(*v):
    return np.array([Q(int(x)) for x in v], dtype=object)


def house(x, y):
    z = x - y
    U = E.astype(object)
    return U if not z @ z else U - (Q(2) / (z @ z)) * np.outer(z, z)


def raw(A):
    d = int(A[0, 0, 0])
    return lambda x, y: Q(1, d) * ((x @ A.reshape(8, 64)).reshape(8, 8).T @ y)


def adaptive(A, H):
    a, b = truncate(H)
    assert b >= Q(1, 15) and a >= Q(3, 10)
    calls = []
    mul = raw(A)

    def use(x, y):
        assert x @ x == 1 and not x[0]
        calls.append(1)
        output = a * y + b * mul(x, y)
        return Q(1, b) * (output - a * y)

    o, u, v, h, k, l, g = (vec(*E[i]) for i in [0, 1, 2, 3, 4, 5, 6])
    r = use(u, v)
    R = house(h, r)
    w = R @ k
    m = use(u, w)
    T = house(R @ l, m) @ R
    p, q = T @ g, T @ vec(*E[7])
    panel = 5 * use((4 * u + 3 * w) * Q(1, 5), v + p)
    tail = panel - sum((panel @ y) * y for y in (o, u, v, r))
    tag = tail @ q
    assert 1 <= abs(tag) <= 7
    z = q if tag > 0 else -q
    n = (4 * z - tail) * Q(1, 3)

    def J(x):
        return (w @ x) * m - (m @ x) * w + (p @ x) * z - (z @ x) * p

    basis = np.stack([o, u, v, r, w, m, n, -J(n)])
    assert np.array_equal(basis @ basis.T, E)
    for i, j in product(range(8), repeat=2):
        assert np.array_equal(mul(basis[i], basis[j]), M[i, j] @ basis)
    assert len(calls) == 3
    return str(tag)


def mate(u, v, w, L):
    # The final argument is the LEFT bracketing.
    return 2 * L[0] * E[0] - L + 2 * ((u @ w) * v - (u @ v) * w - (v @ w) * u)


def controls():
    for i, j, k in product(range(1, 8), repeat=3):
        L = M[i, j] @ M[:, k]
        R = M[j, k] @ M[i]
        assert np.array_equal(mate(E[i], E[j], E[k], L), R)
    tests = []
    for k in (3, 4):
        L = M[1, 2] @ M[:, k]
        R = M[2, k] @ M[1]
        assert np.array_equal(L - R, (2 if k == 4 else 0) * E[7])
        tests.append([L.tolist(), R.tolist(), (L - R).tolist()])
    return tests


def run(times, inputs):
    S = signed()
    results = catalogue(S)
    residual = controls()
    tests = []
    V = [v.tolist() for v in E] + [
        [1, -2, 3, 1, 2, 5, -4, 3],
        [2, 3, 5, 7, 1, 3, 4, -1],
        [0, 2, -3, 4, 1, -1, 3, 1],
    ]
    for i, s in enumerate(V):
        for h in (1, -1):
            A = spun(s, h)
            dims = fixed(A)
            assert dims == [int(h == 1), int(h == -1)]
            height = (1, 2, 3, 4, 13)[i % 5]
            tests.append([s, h, dims, height, adaptive(A, height)])
    return {"residual": residual, "signed": results, "spin": tests}

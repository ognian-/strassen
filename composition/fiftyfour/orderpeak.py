"""Height-one component with no bound assumed on the intervening basis entries."""

from collections import Counter
from itertools import combinations, product
from math import prod

import numpy as np

from ..fiftythree.rigidboxes import evaluation
from ..fortyseven.common import get
from ._editframes import exact
from ._paired import groups, height
from .ternary import binary, code, normal, normal_column
from .twoheight import install, inverse3


def moves(X):
    for i, j, z in product(range(len(X)), range(len(X)), (1, -1)):
        if i != j:
            U = X.copy()
            U[:, i] += z * X[:, j]
            yield (i, j, z), code(normal(U))


def local(W, N):
    """All signed unimodular frames modulo column signs and permutations."""
    for r, s in combinations(W, 2):
        a, b = r
        c, d = s
        det = a * d - b * c
        if det:
            break
    else:
        raise ValueError("two independent rows required")
    inv = np.array([[d, -b], [-c, a]])
    rays = []
    for y in [(1, 0), (0, 1), (1, 1), (1, -1)]:
        u = inv @ y
        if (u % det).any():
            continue
        v = normal_column(u // det)
        if abs(W @ v).max() <= 1:
            rays.append(v)
    nodes = set()
    for x, y in combinations(rays, 2):
        U = normal(np.column_stack([x, y]))
        a, b, c, d = U.flat
        if abs(a * d - b * c) != 1:
            continue
        if abs(N @ np.array([[d, -c], [-b, a]])).max() <= 1:
            nodes.add(code(U))
    remain = nodes.copy()
    parts = []
    while remain:
        q = [min(remain)]
        remain.remove(q[0])
        for h in q:
            for _, j in moves(np.array(h).reshape(2, 2)):
                if j in remain:
                    q.append(j)
                    remain.remove(j)
        parts.append(frozenset(q))
    return parts


def allparts(F, x):
    X = np.array(x).reshape(3, 3)
    H = install(F, X, inverse3(X))
    assert np.array_equal(evaluation(H), exact(4, [0]))
    rows = []
    for I in groups(H).values():
        if len(I) == 1:
            if height([H[I[0]]]) > 1:
                return []
            continue
        i, j = I
        t, n, w = H[i]
        s, b, y = H[j]
        assert np.array_equal(s, t)
        D = local(np.column_stack([w, y]), np.column_stack([n, b]))
        if not D:
            return []
        rows.append(D)
    return list(product(*rows))


def zero(C):
    return all((1, 0, 0, 1) in d for d in C)


def project(x, C):
    addr = binary(np.array(x).reshape(3, 3))
    opts = [sorted({binary(np.array(t).reshape(2, 2)) for t in s}) for s in C]
    return {(addr, j) for j in product(*opts)}


def whole(F, *, expanded=False):
    bank = {}

    def states(x):
        if x not in bank:
            bank[x] = allparts(F, x)
        return bank[x]

    root = code(np.eye(3, dtype=int))
    start = next((root, i) for i, t in enumerate(states(root)) if zero(t))
    visits = [start]
    D = {start: 0}
    adjacency = {}
    for v in visits:
        x, i = v
        adjacency[v] = []
        C = bank[x][i]
        for op, y in moves(np.array(x).reshape(3, 3)):
            for j, E in enumerate(states(y)):
                if all(a & b for a, b in zip(C, E, strict=True)):
                    t = y, j
                    adjacency[v].append(t)
                    if t not in D:
                        D[t] = D[v] + 1
                        visits.append(t)
    assert all(v in adjacency[t] for v, r in adjacency.items() for t in r)
    if expanded:
        return [(x, bank[x][i]) for x, i in visits]
    first = [start]
    fixed = {start}
    for v in first:
        for t in adjacency[v]:
            x, i = t
            if t not in fixed and zero(bank[x][i]):
                first.append(t)
                fixed.add(t)
    ordered = set()
    seen = set()
    by_depth = Counter()
    for v in visits:
        x, i = v
        A = project(x, bank[x][i])
        if v in fixed:
            ordered.update(A)
        by_depth[D[v]] += 6 * len(A - seen)
        seen.update(A)
    return {
        "basis_tests": len(bank),
        "bases": len({x for x, i in visits}),
        "components": len(visits),
        "edges": sum(map(len, adjacency.values())) // 2,
        "max_common": max(max(map(abs, x)) for x, i in visits),
        "max_local": max(
            max(map(abs, j)) for x, i in visits for S in bank[x][i] for j in S
        ),
        "vertices": sum(prod(map(len, bank[x][i])) for x, i in visits),
        "heights": sorted(by_depth.items()),
        "ordered": 6 * len(ordered),
        "free": 6 * len(seen),
        "example": min(seen - ordered) if seen - ordered else None,
    }


def run(times, inputs):
    r = get("blockexposure", inputs)["orbits"][-1]
    F = [tuple(map(np.array, s)) for s in r["base"]]
    result = whole(F)
    assert result["ordered"] >= r["one"]["ordered"]
    assert r["one"]["interleaved"] <= result["free"] <= r["target"][0]
    return result

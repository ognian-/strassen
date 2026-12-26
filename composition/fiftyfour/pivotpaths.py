"""Minimum common column spaces, and the price of changing the 15-product list."""

from collections import Counter, defaultdict
from itertools import combinations, pairwise

from ..fiftythree.lift import src
from ..fortyseven.common import get
from ..twentyeight.double import exchange, freeze
from ._pivots import (
    canonical,
    columns,
    encode,
    invariant,
    orbit,
    rankones,
    restore,
    separate,
    triangle,
)
from .common import old


def neighbours(t, P):
    # Split, merge or exchange. At least one of the three positions
    # is empty. The moves form a symmetric relation.
    n = sum(map(bool, t))
    for a, b, c in P:
        d = sum(not t[j] for j in (a, b, c))
        if not d or d == 3 or (n == 17 and d == 2):
            continue
        for i, j, k in ((a, b, c), (b, c, a), (c, a, b)):
            x = t[i]
            if x:
                q = list(t)
                q[i] = 0
                q[j] ^= x
                q[k] ^= x
                yield tuple(q)


def shortest(A, B, P, limit):
    L = {x: None for x in A}
    R = {x: None for x in B}
    U, V = sorted(A), sorted(B)

    def path(x, Y):
        return path(Y[x], Y) + [x] if Y[x] is not None else [x]

    while U and V:
        if len(U) > len(V):
            U, V, L, R = V, U, R, L
        Z = []
        for a in U:
            for b in neighbours(a, P):
                if b in L or sum(map(bool, b)) > limit:
                    continue
                L[b] = a
                Z.append(b)
                if b in R:
                    X = path(b, L)[:-1] + path(b, R)[::-1]
                    return X if X[0] in A else X[::-1]
        U = Z
    return []


def bridge(f, g, axis, X, Y, R, P):
    left = {encode(t, axis, R) for t in X}
    right = {encode(t, axis, R) for t in Y}
    assert not shortest(left, right, P, 16)
    H = shortest(left, right, P, 17)
    assert len(H) == 10
    T = [restore(u, R, axis) for u in H]
    assert T[0] in X and T[-1] in Y and max(map(len, T)) == 17
    assert all(src.tensor(u) == old("lift")["target"] for u in T)
    for t, u in pairwise(T):
        if len(t) == len(u):
            assert u in {freeze(v) for _, v in exchange(t)}
        else:
            a, b = (t, u) if len(t) < len(u) else (u, t)
            [v] = set(a) - set(b)
            x, y = set(b) - set(a)
            (i,) = [j for j in range(3) if x[j] != y[j]]
            assert v[i] == x[i] ^ y[i] and all(x[j] == v[j] for j in range(3) if i != j)
    return [f, g, axis, R, H, list(map(len, T))]


def run(times, inputs):
    panel = get("fivepairs", inputs)
    initial = freeze(panel["control"][0])
    todo = {initial} | {freeze(x[0]) for x in panel["repairs"]}
    orbits = []
    counts = []
    while todo:
        G, degree = orbit(initial if not orbits else min(todo))
        assert not any(set(G) & set(S) for S in orbits)
        assert all(src.tensor(u) == old("lift")["target"] for u in G)
        orbits.append(G)
        counts.append([len(G), len(set(G) & todo), degree])
        todo -= set(G)
    assert [r[:2] for r in counts] == [[72, 1], [72, 12], [144, 36]]
    costs = []
    routes = []
    windows = []
    for axis in range(3):
        F = []
        for G in orbits:
            by = defaultdict(list)
            for t in G:
                A = canonical(columns(t, axis))
                assert len(A) == 15
                by[A].append(t)
            F.append(by)
        for f, g in combinations(range(3), 2):
            hist = Counter()
            options = []
            for x, X in sorted(F[f].items()):
                for y, Y in sorted(F[g].items()):
                    A = canonical(x + y)
                    hist[len(A)] += 1
                    if len(A) != 17:
                        continue
                    R = rankones(A)
                    P = triangle(R)
                    t = encode(X[0], axis, R)
                    u = encode(Y[0], axis, R)
                    compatible = invariant(t, P) == invariant(u, P)
                    cert = separate(A, R, t, u)
                    windows.append([axis, f, g, x, y, len(R), len(P), compatible, cert])
                    if compatible:
                        options.append((len(P), A, X, Y, R, P))
            costs.append([axis, f, g, len(F[f]), len(F[g]), sorted(hist.items())])
            assert min(hist) == 17
            if (axis, f, g) in [(1, 0, 1), (2, 0, 2), (1, 1, 2)]:
                _, _, X, Y, R, P = min(options)
                routes.append(bridge(f, g, axis, X, Y, R, P))
    assert len(windows) == 66 and len(routes) == 3
    return {"orbits": counts, "dimensions": costs, "windows": windows, "routes": routes}

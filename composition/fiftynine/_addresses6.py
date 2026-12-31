"""Transport both scalar tensors by signed pair permutations, then undo the gauge."""

from itertools import combinations, pairwise, permutations, product
from math import prod

from sympy import solve_poly_system, sympify

from ..fiftyseven._magnitudes import cells, equations
from ..fiftyseven._singlecell import sign
from ._realpairs import field, look, predicted
from .sixlift import domain


def coordinates(n, w):
    # Return an actual map realizing the normal form used in LVIII.
    U, V = ([t for j in v for t in divmod(j, 16)] for v in [w[:n], w[n:]])
    m = 8 - n
    _, M = cells(n, w)
    a = [sum(M[i, j][3] for j in range(n, 8)) for i in range(n)]
    b = [sum(M[i, j][3] for i in range(n)) for j in range(n, 8)]
    pivots = [
        (a[i], b[j], i, j) for i, j in product(range(n), range(m)) if M[i, n + j][3]
    ]
    best = max(q[:2] for q in pivots)
    original = [sum(((x & y).bit_count() % 2) << j for j, y in enumerate(V)) for x in U]
    bound = 1 << (2 * m)
    winner = None
    for A, B, I, J in pivots:
        if (A, B) != best:
            continue
        for perm in permutations([i for i in range(m) if i != J]):
            if any(b[i] < b[j] for i, j in pairwise(perm)):
                continue
            for z in product(range(2), repeat=m):
                cols = [(2 * j + k) ^ z[j] for j in (J, *perm) for k in range(2)]
                pos = [
                    sum(((x >> j) & 1) << i for i, j in enumerate(cols))
                    for x in original
                ]
                marked = [y if not y & 1 else (bound - 1) ^ y for y in pos]
                for h in [2 * I, 2 * I + 1]:
                    y = [q ^ marked[h] for q in marked]
                    rows = sorted(
                        (
                            min(y[k], y[k + 1]),
                            max(y[k], y[k + 1]),
                            k + int(y[k] > y[k + 1]),
                        )
                        for k in range(0, 2 * n, 2)
                        if k != 2 * I
                    )
                    result = (y[h ^ 1], *[t[:2] for t in rows])
                    if winner is None or result < winner:
                        winner = result
                        changes = [
                            (k, (-1) ** (pos[k] & 1))
                            for u in [h, *[v for a, b, v in rows]]
                            for k in (u, u ^ 1)
                        ]
                        changes.extend(
                            (2 * n + j, (-1) ** ((marked[h] >> k) & 1))
                            for k, j in enumerate(cols)
                        )
    return winner, changes


def transport(A, B, X):
    assert A[0] == B[0]
    v = [s for p in X for s in p]
    w = [None] * 16
    for (i, p), (j, q) in zip(A[1], B[1], strict=True):
        w[j] = v[i] * p * q
    return list(zip(w[::2], w[1::2], strict=True))


def convert(n, w, d, branch):
    K = field()
    R, *gens = domain(d)
    eq, avoid, _, weights, scale, _ = equations(n, w, R, gens)
    env = [K.from_sympy(x) for x in branch]

    def val(p):
        return sum(
            K.convert(int(c)) * prod(q**e for e, q in zip(idx, env, strict=True) if e)
            for idx, c in p.items()
        )

    assert all(map(val, avoid)) and not any(map(val, eq))
    return [tuple(map(val, p)) for p in weights], val(scale)


def inspect(n, w, d, X, scale):
    D, M = cells(n, w)
    anchor = next((i, j) for (i, j), v in M.items() if v[3])
    U = {}
    for i, j in M:
        a, b = X[i]
        c, e = X[j]
        x, y = divmod(w[i], 16)
        p, q = divmod(w[j], 16)
        assert a and b and c and e
        assert (
            a * (c * sign(x, p) + e * sign(x, q))
            + b * (c * sign(y, p) + e * sign(y, q))
            == 4 * scale
        )
        U[i, j] = b * (e * sign(x, p) - c * sign(x, q)) - a * (
            e * sign(y, p) - c * sign(y, q)
        )
    i, j = anchor
    assert U[i, j] and all(U[p, q] * U[i, j] == U[p, j] * U[i, q] for p, q in M)
    for k, l in combinations(range(8), 2):
        if (
            (k < n) == (l < n)
            and D[k] == D[l]
            and any(
                tuple(t * e for t in X[k]) == q
                for e in (-1, 1)
                for q in (X[l], X[l][::-1])
            )
        ):
            return ["copy"]
    r = look(n, w, X, anchor)
    if n == 5:
        return ["live5" if r[0][1] else "lines", r]
    if not all(r):
        return ["extra", r]
    assert all(len(q) == 2 for p in r for q in p)
    return [
        "tests",
        [[x, y, *predicted(n, w, d, anchor, X, scale, [x, y])] for x, y in product(*r)],
    ]


def reopen(n, d, group, polys):
    G = list(map(sympify, polys))
    if any(len(p.free_symbols) == 1 and not p.as_poly().count_roots() for p in G):
        return ["nonreal", []]
    R = domain(d)[0]
    branches = solve_poly_system(G, *R.symbols, strict=True)
    maps = [coordinates(n, w) for w in group]
    results = []
    for sol in branches:
        if any(x.is_real is False for x in sol):
            continue
        X, scale = convert(n, group[0], d, sol)
        checks = [
            inspect(n, w, d, transport(maps[0], b, X), scale)
            for b, w in zip(maps, group, strict=True)
        ]
        results.append([list(map(str, sol)), checks])
    return ["finite", results]

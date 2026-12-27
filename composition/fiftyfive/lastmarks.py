"""Full four-mark incidence test for a seven-slot conic and three scalar axes."""

from collections import Counter
from functools import cache
from itertools import combinations as C
from itertools import permutations as P
from itertools import product

import sympy as sp

from . import _axispoints as pt
from . import fiveaxes as f

Y = sorted(f.Y)


def layouts():
    t = sp.Symbol("t")
    for name, v, d in [
        ("triple", [1, 1, 1, t], 4),
        ("square", [1, 1, t, t], 6),
        ("ratio", [1, 1, 1, 3], 4),
        ("unit", [1, 1, 1, 1], None),
    ]:
        g = []
        for U, F in f.rep(v):
            vals = f.linear(F)
            assert all(
                sp.expand(x - a - b * t) == 0 for x, (a, b) in zip(F, vals, strict=True)
            )
            g.append((U, vals))
        V = f.linear(v)
        Q = [u for u in g if len(u[0]) == 2 and set(u[0]) == {0, d}]
        T = [u for u in g if len(u[0]) == 3]
        if name == "unit":
            Q = [((0, 8), tuple((0, 1) if y & 8 else (1, 0) for y in range(16)))]
            for x, h in product((0, 8), range(1, 8)):
                T.append(
                    (
                        (x, h, h + 8),
                        tuple(
                            (f.s(x, y), f.s(h, y) - f.s(h + 8, y)) for y in range(16)
                        ),
                    )
                )
        if name == "ratio":
            for x, h in product((0, 8), (4, 12)):
                # Split weight -1 at d into two, +2 at 0, and vice versa
                T.append(
                    (
                        (x, 4, 12),
                        tuple(
                            (2 * f.s(x, y) - f.s(4, y), f.s(4, y) - f.s(12, y))
                            for y in range(16)
                        ),
                    )
                )
                T.append(
                    (
                        (h, 0, 8),
                        tuple(
                            (-f.s(h, y) + 2, f.s(0, y) - f.s(8, y)) for y in range(16)
                        ),
                    )
                )
            T = list({(a, b): (a, b) for a, b in T}.values())
        assert len(Q) == 1
        for small in (True, False):
            for rows in f.groups(T, 1 if small else 3, (Q[0],) if small else ()):
                if name == "ratio" and not any(
                    {x % 8 for x in z} == {1, 2, 7} for z, F in rows
                ):
                    continue
                assert all(tuple(F[y] for y in (0, 1, 2, 4)) == V for _, F in rows)
                openx = set(range(16)) - set().union(*(set(x) for x, F in rows))
                for B in C(sorted(openx), 7):
                    yield name, small, V, rows, B


@cache
def transforms(V):
    return [
        [pt.tr(j, p, q) ^ h for j in range(16)]
        for p in P(range(4))
        if tuple(V[i] for i in p) == V
        for q in range(8)
        for h in (0, 8)
    ]


def representatives(all_counts):
    seen = set()
    for name, small, V, rows, B in layouts():
        all_counts[name, small] += 1

        def key(U, name=name, B=B, rows=rows):
            return (
                name,
                tuple(sorted(U[x] for x in B)),
                tuple(sorted(tuple(sorted(U[x] for x in a)) for a, _ in rows)),
            )

        if key(range(16)) in seen:
            continue
        for U in transforms(V):
            seen.add(key(U))
        yield name, small, V, rows, B


def p(x):
    from math import gcd

    g = gcd(*x)
    if not g:
        return ()
    if next(t for t in x if t) < 0:
        g = -g
    return tuple(t // g for t in x)


def meet(u, v):
    a, b, c = u
    x, y, z = v
    return p((b * z - c * y, c * x - a * z, a * y - b * x))


def dot(u, v):
    return sum(i * j for i, j in zip(u, v, strict=True))


@cache
def project(B):
    H = sp.Matrix([[f.s(x, y) for x in B] for y in range(16)])
    V = H[[0, 1, 2, 4], :]
    if V.rank() < 4:
        return None
    N = sp.Matrix.hstack(*V.nullspace())
    assert all((u * 2).is_integer for u in N)
    S = tuple(tuple(int(u * 2) for u in r) for r in N.tolist())
    if any(not any(r) for r in S):
        return None
    Y = tuple(tuple(int(u * 2) for u in r) for r in (H * N).tolist())
    return S, Y


def meet_constraints(S, N):
    E = {p(x) for x in S}
    D = {i: p(N[i]) for i in Y}
    G = {}
    for i, j in C(Y, 2):
        u, v = D[i], D[j]
        if u == v:
            g = (0, ())
        elif u and v:
            g = (1, meet(u, v))
        else:
            g = (2, u or v)
        G[i, j] = g

    def rec(active, edges, g):
        if not active:
            d, z = g
            if d == 2:
                if z in E:
                    return
                if sum(min(2, n) for n in Counter(meet(z, v) for v in S).values()) < 5:
                    return
                if any(G[e][0] == 1 and z in [D[i] for i in e] for e in edges):
                    return
            yield edges, g
            return
        i = active[0]
        for j in active[1:]:
            a, b = sorted([g, G[i, j]])
            if a[0] == 0 or a == b:
                t = b
            elif a[0] == b[0] == 1:
                t = (2, meet(a[1], b[1]))
            elif a[0] == 1 and not dot(a[1], b[1]):
                t = b
            else:
                continue
            yield from rec([x for x in active[1:] if x != j], (*edges, (i, j)), t)

    yield from rec(Y, (), (0, ()))


@cache
def raw(B):
    A = project(B)
    if A is None:
        return []
    return list(meet_constraints(*A))


def intersect(q, r):
    if q is None:
        return r
    if r is None:
        return q
    return q & r


def params(F, edges, forbid):
    X = None
    for i, j in edges:
        X = intersect(X, f.edge(F[i], F[j]))
        if X is not None and not X - forbid:
            return set()
    return None if X is None else X - forbid


def zeq(v):
    for a, b in v:
        if a or b:
            return f.roots(0, b, a)
    return None


def restrict(q, F, edges, d, z, N, S):
    R = []
    for i, j in edges:
        for k in range(1, len(F[i])):
            a, b = f.sub(F[i][0], F[i][k])
            c, m = f.sub(F[j][0], F[j][k])
            Y = tuple(
                (u * c - v * a, u * m - v * b) for u, v in zip(N[i], N[j], strict=True)
            )
            if not any(x != (0, 0) for x in Y):
                continue
            if d == 2:
                q = intersect(q, f.eqn(Y, [(x, 0) for x in z]))
            if d == 1:
                q = intersect(
                    q,
                    zeq(
                        [
                            (
                                sum(x * y for (x, _), y in zip(Y, z, strict=True)),
                                sum(x * y for (_, x), y in zip(Y, z, strict=True)),
                            )
                        ]
                    ),
                )
            if any(f.eqn(Y, [(v, 0) for v in row]) is None for row in S):
                q = intersect(q, zeq(Y))
            for T in R:
                q = intersect(q, f.eqn(Y, T))
            R.append(Y)
            if q == set():
                return q
    return q


def controlled(name, small, rows):
    moving = [i for i, (_, F) in enumerate(rows) if any(b for a, b in F)]
    distinct = name in ("unit", "ratio")
    if distinct:
        assert len(moving) <= 2
    omit = moving if distinct and len(moving) == 2 else [None]
    F = [
        tuple(
            zip(*(values for j, (_, values) in enumerate(rows) if j != h), strict=True)
        )
        for h in omit
    ]
    if not distinct or (name == "unit" and small):
        forbidden = {-1, 0, 1}
    elif name == "unit":
        forbidden = {0}
    else:
        forbidden = set()
    return F, forbidden


def last_quad(rows, B, T, edges):
    (q,) = T
    (t,) = q
    quad = sorted(set(range(16)) - set(B) - set().union(*(set(z) for z, _ in rows)))
    V = sp.Matrix([[f.s(x, y) for x in quad] for y in range(16)])
    D = V[[0, 1, 2, 4], :]
    assert D.rank() == 4
    w = D.inv() * sp.Matrix([1, 1, t, t])
    assert 0 in w
    Z = (V * w).row_join(
        sp.Matrix([[a + b * t for _, X in rows for a, b in [X[j]]] for j in range(16)])
    )
    fail = [list(E) for E in edges if Z[[*E, 0], :].det() != 0]
    assert fail
    return {
        "B": B,
        "scalar": [r[0] for r in rows],
        "remaining": quad,
        "t": str(t),
        "weights": [str(y) for y in w],
        "matching": edges,
        "failures": fail,
    }


def run(times, inputs):
    hist = Counter()
    all_counts = Counter()
    final = []
    for name, small, _V, rows, B in representatives(all_counts):
        key = (name, small)
        hist[*key, "representatives"] += 1
        if not raw(B):
            continue
        hist[*key, "supports"] += 1
        S, N = project(B)
        Fs, forbid = controlled(name, small, rows)
        for e, (d, z) in raw(B):
            hist[*key, "matchings"] += 1
            X = [params(F, e, forbid) for F in Fs]
            if any(q == set() for q in X):
                continue
            hist[*key, "scalar"] += 1
            T = []
            for F, q in zip(Fs, X, strict=True):
                r = restrict(q, F, e, d, z, N, S)
                if r is not None:
                    r = r - forbid
                    if not r:
                        break
                T.append(r)
            else:
                assert name == "square" and small
                hist[*key, "pencils"] += 1
                final.append(last_quad(rows, B, T, e))
    rows = [
        [
            a,
            b,
            n,
            *[
                hist[a, b, p]
                for p in (
                    "representatives",
                    "supports",
                    "matchings",
                    "scalar",
                    "pencils",
                )
            ],
        ]
        for (a, b), n in sorted(all_counts.items())
    ]
    assert len(final) == 16
    return {"counts": rows, "last": final}

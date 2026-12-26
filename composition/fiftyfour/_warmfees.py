"""Exact lower boxes for beating all pure rules. Endpoints of the three fee coordinates."""

from fractions import Fraction as F
from functools import cache
from itertools import combinations
from math import gcd

from ._warmplans import measure
from .common import old


def types(c):
    return (c | c >> 3) & 7


def allowed(z, m):
    return not types(z) & ~m


def height(B, P):
    r, w, p = P
    return max(b + x * r + y * w + z * p for b, x, y, z in B)


def bill(L, P, mode=7, ban=0):
    best = [None] * 7
    for j, (a, u, z, B, _) in enumerate(L):
        if not (z & ban or not allowed(z, mode)) and height(B, P) <= 18:
            for i in range(a, 7):
                if best[i] is None or best[i] > (u, j):
                    best[i] = (u, j)
    return best


def prices(L, P, mode=7, ban=0):
    return [v[0] if v else -1 for v in bill(L, P, mode, ban)]


def compare(T):
    prior = old("marks")
    checks = 0
    for kind in ("fixed", "full"):
        for mode, (R, Q) in prior[kind].items():
            for fee, V in Q:
                assert V == prices(T[kind], [F(fee)] * 3, int(mode)), (kind, fee, V)
                checks += 1
    for key, mode, fee, V in old("unchanged")["results"]:
        w = prices(T["drop" if key == "drop" else "groups"], [fee] * 3, mode)
        assert [r[0][0] if r else -1 for r in V] == w
        checks += 1
    return checks


def cut(t):
    b, r, w, p = t
    g = gcd(18 - b, r, w, p)
    return tuple(i // g for i in (18 - b, r, w, p))


def bounds(B):
    return tuple(sorted({cut(t) for t in B if any(t[1:])}))


def cross(x, y):
    a, b, c = x
    p, q, r = y
    return b * r - c * q, c * p - a * r, a * q - b * p


def dot(x, y):
    return sum(a * b for a, b in zip(x, y, strict=True))


@cache
def vertices(B):
    # Clip only the all-infeasible part of every positive price axis.
    # This leaves one representative for every possible price rule.
    cuts = B + (
        (0, -1, 0, 0),
        (0, 0, -1, 0),
        (0, 0, 0, -1),
        (19, 1, 0, 0),
        (19, 0, 1, 0),
        (19, 0, 0, 1),
    )
    S = set()
    for (a, *x), (b, *y), (c, *z) in combinations(cuts, 3):
        q = cross(y, z)
        d = dot(x, q)
        if not d:
            continue
        v = tuple(
            a * u + b * j + c * h
            for u, j, h in zip(q, cross(z, x), cross(x, y), strict=True)
        )
        if d < 0:
            v = tuple(-i for i in v)
            d = -d
        if all(dot(e[1:], v) <= d * e[0] for e in cuts):
            S.add(tuple(F(t, d) for t in v))
    return tuple(sorted(S))


@cache
def included(B, C):
    return all(dot(t[1:], v) <= t[0] for v in vertices(B) for t in C)


def replay_vertices(game, L):
    points = set()
    paths = 0
    for a, e, z, B, word in L:
        q, _T = measure(game, word)
        assert (a, e, z, tuple(map(tuple, B))) == q[:4]
        assert vertices(bounds(B))
        for v in vertices(bounds(B)):
            assert height(q[3], v) <= 18
            paths += 1
            points.add(v)
    return points, paths


def pure(L):
    # Each entry gives the largest fee of one edit type at a joint budget
    # (marks, total exceptions). Missing means it already fails for free.
    H = {}
    for m, u, code, B, W in L:
        c = types(code)
        if c.bit_count() != 1:
            continue
        d = c.bit_length() - 1
        f = min(F(18 - b, T[d]) for b, *T in B if T[d])
        for a in range(m, 6):
            H[a, u, d] = max(f, H.get((a, u, d), -1))

    def threshold(m, u, d):
        return max(
            (f for (i, z, j), f in H.items() if i == m and j == d and z <= u),
            default=-1,
        )

    return threshold


def edge(B, U):
    # x >= 0 and x_i > U_i on each present threshold. If there is a
    # point, the first simultaneous open displacement gives a witness.
    x = tuple(max(F(0), v) for v in U)
    d = tuple(int(v >= 0) for v in U)
    gap = F(1)
    for b, *c in B:
        y = 18 - b - dot(c, x)
        if y < 0:
            return None
        w = dot(c, d)
        if w:
            gap = min(gap, F(y, w))
    if not gap:
        return None
    return x, tuple(i + gap * j for i, j in zip(x, d, strict=True))


def strict_rows(L):
    threshold = pure(L)
    items = []
    for j, (a, e, code, B, W) in enumerate(L):
        if types(code).bit_count() < 2:
            continue
        for m in range(a, 6):
            U = tuple(threshold(m, e, d) for d in range(3))
            val = edge(B, U)
            if val is None:
                continue
            _x, P = val
            integer = tuple(int(t) + 1 if t >= 0 else 0 for t in U)
            if height(B, integer) > 18:
                integer = None
            pure_cost = [prices(L, P, 1 << d)[m] for d in range(3)]
            winner = bill(L, P)[m]
            assert winner[0] <= e and all(v < 0 or v > e for v in pure_cost)
            items.append(
                [
                    m,
                    e,
                    j,
                    list(map(str, U)),
                    list(map(str, P)),
                    integer,
                    winner,
                    pure_cost,
                ]
            )
    return items


def candidate(L, m, A):
    """Minimum exception entries sufficient for the whole orthant under policy A."""
    others = []
    for j in sorted(
        (j for j in range(len(L)) if L[j][0] <= m and A(L[j][2])),
        key=lambda j: (L[j][1], j),
    ):
        U = bounds(L[j][3])
        if not any(included(U, B) for i, B in others):
            others.append((j, U))
    return others


def excludes(B, x):
    return any(dot(a[1:], x) > a[0] for a in B)


@cache
def outside(B, others, lower=()):
    """Is there a point of B outside every one of the competitors?

    Lower contains reversed strict inequalities. For a face of any
    dimension the vertex barycenter satisfies all strict inequalities
    iff the closure contains a point satisfying them simultaneously.
    """
    W = vertices(B + lower)
    if not W:
        return None
    x = tuple(sum(v) / len(W) for v in zip(*W, strict=True))
    if any(dot(h[1:], x) == h[0] for h in lower):
        return None
    if all(excludes(A, x) for A in others):
        return x
    # Cut on a competitor covering x. A solution must violate at least
    # one of its inequalities strictly. Discard empty children.
    opts = []
    for A in others:
        if not excludes(A, x):
            rows = [h for h in A if any(dot(h[1:], z) > h[0] for z in W)]
            if not rows:
                return None
            opts.append((len(rows), A, rows))
    _, R, L = min(opts)
    Q = tuple(a for a in others if a != R)
    for h in L:
        bound = tuple(-t for t in h)
        z = outside(B, Q, tuple(sorted((*lower, bound))))
        if z is not None:
            return z
    return None


def shortlist(L):
    # For each mark cap and phase allowance, keep a pointwise-sufficient
    # set. A row is deleted only when one retained plan covers it.
    H = []
    for j in sorted(range(len(L)), key=lambda i: (L[i][1], L[i][0], L[i][2], i)):
        m, _u, c, B, _W = L[j]
        P = bounds(B)
        if not any(a <= m and not z & ~c and included(P, U) for i, a, z, U in H):
            H.append((j, m, c, P))
    return H


def change(L, m, A, H):
    choices = [(j, B) for j, a, c, B in H if a <= m]
    for j, B in choices:
        n = L[j][1]
        if A(L[j][2]):
            continue
        O = []
        for i, C in choices:
            if L[i][1] > n:
                continue
            if not A(L[i][2]) or any(included(C, D) for D in O):
                continue
            if included(B, C):
                break
            O = [v for v in O if not included(v, C)]
            O.append(C)
        else:
            P = outside(B, tuple(sorted(O)))
            if P is not None:
                rows = [
                    (u, i)
                    for i, (a, u, z, V, W) in enumerate(L)
                    if a <= m and height(V, P) <= 18
                ]
                U = min(rows)
                worst = min(((v, h) for v, h in rows if A(L[h][2])), default=None)
                assert U[0] <= n and (not worst or worst[0] > n)
                return [list(map(str, P)), U, worst]
    return None

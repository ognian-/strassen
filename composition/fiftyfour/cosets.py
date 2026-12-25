"""Equal marks in a plane. Simultaneous projections, and the five-position obstruction."""

from collections import Counter
from fractions import Fraction as Q
from itertools import combinations as cmb
from itertools import product

import sympy as sp

from .contrasts import H
from .halves import match, pairtest

M = [0, 4, 8]
Y = [y for y in range(16) if y not in M]


def defs(a, D=(1, 2, 3), T=(1, 2, 3)):
    A = (4, 8, 12 + a)
    B = tuple(x ^ d for x, d in zip(A, D))
    C = []
    for i, (x, y) in enumerate(zip(A, B)):
        h, j = sorted(set(range(4 * (i + 1), 4 * (i + 2))) - {x, y})
        C.append((T[i], h, j))
    return A, B, C


def rows(X):
    return tuple(H(X[0], y) + H(X[1], y) - H(X[2], y) - 1 for y in range(16))


def bridge(T):
    return tuple((H(T[0], y) - 1, (H(T[1], y) - H(T[2], y)) // 2) for y in range(16))


def edges(W):
    E = {}
    for y, z in cmb(Y, 2):
        vals = [(v[y], v[z]) for v in W if v[y] or v[z]]
        if any(not a or not b or a == b for a, b in vals):
            continue
        if not vals:
            E[y, z] = None
            continue
        a, b = vals[0]
        if all(a * d == b * c for c, d in vals):
            E[y, z] = (-b, a)
    return E


def prices(W, F):
    E = edges(W)
    res = {}
    for (y, z), v in E.items():
        if v is None:
            res[y, z] = None
            continue
        p, q = v
        w = []
        for f in F:
            (a, b), (c, d) = f[y], f[z]
            u, v = a * p + q * c, b * p + q * d
            if bool(v) != bool(u):
                break
            w.append(-Q(u, v) if v else None)
        else:
            res[y, z] = tuple(w)
    return E, res


def partial(P, R):
    values = list(P)
    for q in R:
        if q is None:
            continue
        for i, w in enumerate(q):
            if w is None:
                continue
            if values[i] and w != values[i]:
                return None
            values[i] = w
    return tuple(values)


def enum6():
    for a, D in product(range(4), product((1, 2, 3), repeat=3)):
        A, B, C = defs(a, D)
        U = rows(A), rows(B)
        F = list(map(bridge, C))
        E, R = prices(U, F)
        for k in (3, 4):
            for o in [None] if k == 3 else Y:
                P = (None, None, None)
                if o is not None:
                    if any(v[o] for v in U) or not all(
                        bool(f[o][0]) == bool(f[o][1]) for f in F
                    ):
                        continue
                    P = tuple(-Q(f[o][0], f[o][1]) if f[o][0] else None for f in F)
                Z = {
                    e: w
                    for e, w in R.items()
                    if o not in e and partial(P, [w]) is not None
                }
                if not Z:
                    continue
                yield a, D, A, B, C, U, F, E, Z, k, o, P


def lists(Z, P, m):
    if not m:
        yield (), P
        return
    for e, w in Z.items():
        u = partial(P, [w])
        if u:
            for L, t in lists(
                {f: s for f, s in Z.items() if e < f and not set(e) & set(f)}, u, m - 1
            ):
                yield (e, *L), t


def triple(W, V):
    M = sp.Matrix([[1] * 3] + [[w[i] for i in V] for w in W])
    N = M.row_join(sp.eye(M.rows)[:, 0])
    R, p = N.rref()
    return 3 not in p and all(
        row[3] or sum(bool(r) for r in row[:3]) != 1 for row in R.tolist()
    )


def projected():
    """Two W groups, up to simultaneous change of coordinates."""
    off = [y for y in Y if y % 4]
    survivors = []
    tested = 0
    for a, b in product([1, 2, 3], repeat=2):
        A = tuple((u // -2, v) for u, v in bridge((1, 4, 4 + a)))
        B = tuple((u // -2, v) for u, v in bridge((2, 8, 8 + b)))
        for t in (None, 1, -1):
            for i, j in cmb(off, 2):
                for J in match(A, t, [y for y in off if y not in (i, j)]):
                    tested += 1
                    if not pairtest(J, A, B, t):
                        continue
                    # If the two remaining readings coincide the coefficient
                    # on the first change would have to vanish. Otherwise
                    # they would have to pass the six-pair test.
                    assert A[i][0] == A[j][0] and A[i][1] != A[j][1]
                    assert not pairtest((*J, (i, j)), A, B, t)
                    survivors.append([a, b, t, J, [i, j]])
    assert len(survivors) == 8
    return {"tested": tested, "five": survivors}


def run(times, inputs):
    hist = Counter()
    residual = []
    for a, D, A, B, C, U, F, E, Z, k, o, P in enum6():
        for m in (3, 4) if k == 3 else (1, 2, 3):
            for L, t in lists(Z, P, m):
                W = [tuple(b + p * c for b, c in f) for f, p in zip(F, t) if p]
                e = edges([*U, *W])
                if not all(q in e for q in L):
                    continue
                hist[f"{k}/{m}"] += 1
                if k == 3:
                    assert m == 3 and all(E[q] is None for q in L)
                else:
                    assert m <= 2 and sum(bool(p) and abs(p) == 2 for p in t) >= 2
                    if m == 2:
                        slots = sorted(set(Y) - set(sum(L, ())) - {o})
                        assert len(slots) == 8
                        R = []
                        for V in cmb(slots, 3):
                            if not triple([*U, *W], V):
                                continue
                            K = sorted(set(slots) - set(V))
                            matrix = sp.Matrix([[w[i] for i in K] for w in [*U, *W]])
                            assert matrix.rank() == 4
                            assert all(x.is_Integer for x in matrix)
                            R.append(
                                [V, K, [list(map(int, r)) for r in matrix.tolist()]]
                            )
                        assert len(R) == 1
                        residual.append([a, D, o, L, t, R])
    assert len(residual) == 12
    return {
        "patterns": 4 * 3**3,
        "pairs": hist,
        "triples": residual,
        "two": projected(),
    }

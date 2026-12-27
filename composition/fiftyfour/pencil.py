"""Root orders of the moving injection for exact product lists over the rationals."""

from collections import defaultdict
from itertools import count

import numpy as np
from sympy import Matrix, Poly, Rational, Symbol, diag, zeros

from ..fiftythree.rigidboxes import evaluation, standard, target
from ._paired import canonical
from ._veronese import build, raw_four
from .fourteen import expose


def primitive(v):
    x = next(t for t in v if t)
    return tuple(s / x for s in v)


def controls():
    small = [tuple(i.reshape(-1) for i in v) for v in standard()]
    P = build(*raw_four())[0]
    A, b = expose(P)
    E = np.eye(2, dtype=int)
    naive = [(np.eye(4, dtype=int)[k], E[k % 2], E[k // 2]) for k in range(4)]
    _, n, w = P[0]
    # Two equal and opposite extra rank-two terms, plus a separate
    # matched term split into an off-support pair.
    units = np.eye(4, dtype=int)
    F = canonical((0,))
    X = units[0], units[0], units[0]
    Y = units[1], units[0], units[0]
    return {
        "usual": small,
        "fourteen": P,
        "restore": [*A, b],
        "ordinary": naive,
        "crossed": [*F, (X[0] + Y[0], X[1], X[2]), (-Y[0], Y[1], Y[2])],
        "two_extra": [*P, (P[-1][0], n, w), (-P[-1][0], n, w)],
    }


def determinant(vectors):
    m = len(vectors[0][1]) // 2
    r = len(vectors)
    g = 2 * r - 7 * m
    assert np.array_equal(evaluation(vectors), target(m))
    S = [Matrix(s.reshape(2, 2)) for s, n, w in vectors]
    N = [Matrix(n.reshape(2, m)) for s, n, w in vectors]
    W = Matrix.hstack(*(Matrix(w) for s, n, w in vectors))
    pivots = W.rref()[1]
    free = [j for j in range(r) if j not in pivots]
    assert len(pivots) == 2 * m
    groups = defaultdict(list)
    for i, s in enumerate(S):
        k = primitive(s) if s.det() else primitive(s.columnspace()[0])
        groups[k].append(i)
    for c in count(2):
        t = Matrix([1, c])
        if all((s * t).is_zero_matrix is False for s in S) and len(
            {primitive(s * t) for s in S}
        ) == len(groups):
            break
    v = Matrix([-c, 1])
    for n in count(1):
        up = Matrix([n, 1])
        if all((up.T * s * t)[0] for s in S):
            break
    z = Symbol("z")
    u = Matrix([1, 0]) + z * up
    roots = {
        key: -((S[ids[0]] * t)[0]) / (up.T * S[ids[0]] * t)[0]
        for key, ids in groups.items()
    }
    assert len(set(roots.values())) == len(groups)

    def D(b, d):
        return diag(*[(b.T * a * d)[0] for a in S])

    Z = zeros(len(free), m)
    L = Matrix.vstack(*(v.T * a for a in N))
    M = Matrix.vstack(*(a[0, :] for a in N))
    Q = D(u, t) * L
    X = D(up, t) * L
    Y = D(u, Matrix([0, 1])) * L - D(u, t) * M
    assert all(
        (W * a).applyfunc(lambda x: x.expand()).is_zero_matrix for a in (Q, X, Y)
    )
    H = Matrix.vstack(
        Matrix.hstack(X[free, :], Q[free, :], Z),
        Matrix.hstack(Y[free, :], Z, Q[free, :]),
    )
    point = next(i for i in count() if i not in roots.values())
    rows = H.subs(z, point).T.rref()[1]
    assert len(rows) == 3 * m
    omitted = len(free) - sum(j >= len(free) for j in rows)
    cap = 2 * m + g - 2 * omitted
    assert 0 <= omitted <= g
    f = Poly(H[list(rows), :].det(method="domain-ge"), z)
    assert not f.is_zero and f.degree() <= cap
    witness = []
    a = h = 0
    q = f
    for key, ids in groups.items():
        rank = 1 if len(key) == 2 else 2
        n = len(ids)
        d = 2 * m - W[:, [j for j in range(r) if j not in ids]].rank()
        if rank == 1:
            a += d
            assert n >= 2 * d
        else:
            assert d == 0
            h += n
        x = roots[key]
        steps = 0
        while q.eval(x) == 0:
            q = q.exquo(Poly(z - x, z, domain="QQ"))
            steps += 1
        floor = n - (g if rank == 2 else d + omitted)
        defect = 3 * m - H[list(rows), :].subs(z, x).rank()
        assert steps >= defect >= floor
        if not g:
            assert n == 2 * d or rank == 2
            assert steps == defect == floor
        witness.append(
            {
                "terms": ids,
                "rank": rank,
                "root": str(x),
                "covectors": d,
                "lower": max(floor, 0),
                "loss": defect,
                "order": steps,
            }
        )
    rho = r + h - 4 * m
    assert rho >= 0
    if not g:
        assert 2 * a == 3 * m and 2 * h == m and 0 == rho == q.degree()
    # Independent evaluation in the original H coordinates, including
    # two points beyond the polynomial degree.
    for p in (point, cap + 1, cap + 2):
        assert f.eval(p) == H[list(rows), :].subs(z, p).det()
    return {
        "blocks": m,
        "terms": r,
        "gap": g,
        "excess": rho,
        "middle": c,
        "slope": int(up[0]),
        "omitted_second": omitted,
        "free": free,
        "rows": list(rows),
        "degree_bound": cap,
        "coefficients": [str(Rational(x)) for x in f.all_coeffs()],
        "roots": witness,
        "remaining_degree": q.degree(),
    }


def run(times, inputs):
    return {key: determinant(P) for key, P in controls().items()}

"""Pricing named independent clock errors on 8 or 12 with the row-20 wall."""

from functools import cache
from itertools import combinations, pairwise, product

from gmpy2 import mpq as Q

from ..fiftyfive._driftwall import LOW, H
from ..fiftyfour._clockopt import EPS, report, root, strict_left, submul, val
from ..fiftyfour._drift import (
    DEN,
    E0,
    E1,
    EARLY,
    LATE,
    LB,
    UB,
    L,
    R,
    coeff,
    controls,
    cuts,
    jobs,
)

J = Q(".03895")
R8 = 5000 * EPS
R12 = Q(".003")
R20 = Q(".264")
CAPS = (473859, 532468, 532469)


def shield(U, r8, r12, hend):
    d = 10**8 * DEN
    P = [[], [], []]
    for i, (x, y, z) in enumerate(U):
        amount = {8: r8, 12: r12, 20: 26400000000}.get(i, 1)
        a, b = LB * (DEN - amount), UB * (DEN + amount)
        for t in (-1, 1):
            for j, h in enumerate(
                (max(a * t * z, b * t * z), min(a * t * z, b * t * z), 0)
            ):
                P[j].append((t * x * d, t * y * d + h, (i, t)))
    data = [cuts(t, i, hend) for t, i in ((P[0], 5), (P[1], 1), (P[2], 5), (P[2], 1))]
    E = sorted(set.union(*(a for a, r in data)) | {E0, E1, H})
    bad = []
    for a, b in pairwise(E):
        t = (a + b) / 2
        u, v, w, z = (win(t) for e, win in data)
        acc = controls(coeff(u, v, w, z), a, b)
        if a and acc[0] >= 0 or acc[1] >= 0 or acc[2] >= 0:
            bad.append((a, b, u[2], v[2], w[2], z[2]))
    return len(E) - 1, bad


def envelope():
    summary = []
    for j, U in enumerate(jobs()):
        n, T = shield(U, 5000, 300000000, J)
        early = late = 0
        for a, b, *keys in T:
            assert keys[1:] == [(8, 1), (1, 1), (9, 1)]
            if a >= H:
                assert j in EARLY + LATE and keys[0] == (12, 1)
                late += 1
            else:
                assert (
                    E0 <= a < b <= E1 and j in EARLY and keys[0] in ((9, -1), (10, -1))
                )
                early += 1
        summary.append([j, n, early, late])
    return summary


@cache
def adverse(u, e8=0, e9=0, e10=0):
    U = jobs()[1]
    a = U[10][0] - U[9][0]
    b = U[9][1] - U[10][1]
    c = U[9][2] * (1 + e9) - U[10][2] * (1 - e10)

    def row(i, f=False):
        x, y, z = U[i]
        return x * b + a * y, x * c + (
            0 if f else a * z * (1 - e8 if i == 8 else 1 + e9)
        )

    F = submul(tuple(-x for x in row(9)), row(9, True), row(8), row(1, True))
    if u is None:
        return F
    return Q(a, b + u * c)


def nominal(j, k, u, d, a):
    U = jobs()[j]

    def row(i, m=None):
        x, y, z = U[i]
        return x, y + (u * m * z if m is not None else 0)

    return submul(row(k, 1 - d), row(9), row(8, 1 - a), row(1))


def rank(j, h, u, early):
    V = jobs()[j]
    base = [x + h * y for x, y, z in V]
    A = [x + h * (y + u * z) for x, y, z in V]
    E = [
        abs(h * u * z) * {8: R8, 12: R12, 20: R20}.get(i, EPS)
        for i, (x, y, z) in enumerate(V)
    ]
    assert base[9] > max(abs(base[i]) for i in range(22) if i != 9)
    assert min(-base[8], -base[11], base[12]) > base[1]
    assert base[1] > max(abs(base[i]) for i in range(22) if i not in (1, 8, 9, 11, 12))
    assert A[8] - E[8] > max(abs(A[i]) + E[i] for i in range(22) if i != 8)
    if early:
        x = min(-A[i] - E[i] for i in (9, 10))
        y = max(-A[i] + E[i] for i in (9, 10))
        assert min(A[0] - E[0], -A[11] - E[11]) > y
        assert x > max(
            abs(A[i]) + E[i] for i in range(22) if i not in (8, 0, 11, 9, 10)
        )
    else:
        assert min(A[0] - E[0], -A[11] - E[11], -A[10] - E[10]) > max(
            A[12] + E[12], A[20] + E[20]
        )
        if u >= L and h == H:
            for i, (x, y, z) in enumerate(V):
                if i in (0, 8, 10, 11, 12):
                    continue
                for sign in (-1, 1):
                    if i == 20 and sign == 1:
                        continue
                    row = (
                        sign * x,
                        sign * (y + u * z) + u * abs(z) * (R20 if i == 20 else EPS),
                    )
                    top = (V[8][0], V[8][1] + u * V[8][2] * (1 - R8))
                    assert max(controls(submul(row, V[9][:2], top, V[1][:2]), H, J)) < 0


def budget(j, k, h, u, a):
    U = jobs()[j]
    return Q(val(nominal(j, k, u, 0, a), h), h * u * U[k][2] * (U[9][0] + h * U[9][1]))


def controls4(f):
    a, b, c, d = [f(H + (J - H) * i / 3) for i in range(4)]
    return min(a, 18 * b - 9 * c - 5 * a + 2 * d, 18 * c - 9 * b - 5 * d + 2 * a, d) > 0


def guards():
    V = jobs()
    for j in EARLY:
        assert V[j][:20] == V[1][:20]
        for h, u in product((E0, E1), (L, R)):
            rank(j, h, u, True)
    for j in EARLY + LATE:
        assert V[j][:20] == V[6 if j in EARLY else 18][:20]
        for h, u in product((H, J), (LOW, L, R)):
            rank(j, h, u, False)
        for h in (H, J):
            for u in (L, R):
                for s in (-EPS, EPS):
                    x, y, z = V[j][20]
                    assert x + h * (y + u * z * (1 + s)) < V[j][12][0] + h * (
                        V[j][12][1] + u * V[j][12][2] * (1 + EPS)
                    )
                    x, y, z = V[6 if j in EARLY else 18][20]
                    X, Y, Z = V[j][20]
                    assert X + h * (Y + u * Z * (1 - R20)) <= x + h * (
                        y + u * z * (1 - R20)
                    )
                    assert Z < 0
    U = V[1]
    assert U[8][2] > 0 and U[9][2] < 0 and U[10][2] > 0
    for u, a, b, c in product((L, R), (0, R8), (0, EPS), (0, EPS)):
        assert E0 < adverse(u, a, b, c) < E1
        F = adverse(None, a, b, c)
        assert val(F, L) < 0 < val(F, R) and F[1] + 2 * F[2] * u > 0
        for k, x, sign in ((9, b, -1), (10, -c, 1)):

            def v(i, z, u=u):
                return U[i][0], U[i][1] + u * U[i][2] * (1 + z)

            A = submul(tuple(-w for w in v(k, x)), U[9][:2], v(8, -a), U[1][:2])
            assert all(sign * (A[1] + 2 * A[2] * h) > 0 for h in (E0, E1))
    for j, k in product((6, 18), (12, 20)):
        assert V[j][8][2] > 0 and V[j][k][2] < 0
        for d, a in product((0, R12 if k == 12 else R20), (0, R8)):
            f = nominal(j, k, LOW, d, a)
            g = nominal(j, k, R, d, a)
            assert min(controls([x - y for x, y in zip(f, g, strict=True)], H, J)) > 0
            assert min(F[1] + 2 * F[2] * h for h in (H, J) for F in (f, g)) > 0
        for u, a in product((L, R), (0, R8)):

            def test(h, k=k, u=u, a=a):
                return (
                    (budget(6, k, h, u, a) - budget(18, k, h, u, a))
                    * h
                    * (V[6][9][0] + h * V[6][9][1])
                    * (V[18][9][0] + h * V[18][9][1])
                )

            assert controls4(test)
    for q, a in product((L, R), (0, R8)):
        assert EPS < budget(18, 12, J, q, a) < R12 < budget(18, 12, H, q, a)
        assert budget(18, 20, J, q, a) < R20 < budget(18, 20, H, q, a)
    return True


@cache
def quote(n, a=0, b=0, c=0):
    return strict_left(adverse(None, a, b, c), n)[0]


def radius(k, q, a, d):
    return root(nominal(18, k, q, d, a), H, J, 120)


def frame(A):
    return report(A, 24)


@cache
def pairtest(b):
    from math import lcm

    F = adverse(None, 0, b)
    G = adverse(None, 1, b)
    M = lcm(*(x.denominator for x in (*F, *G)))
    return tuple(int(f * M) for f in F), tuple(
        int((g - f) * M) for f, g in zip(F, G, strict=True)
    )


def raw(q, b):
    f, g = pairtest(b)
    m, n = q.numerator, q.denominator

    def at(P):
        return (P[0] * n + P[1] * m) * n + P[2] * m * m

    return -at(f), at(g)


def onset(q, b):
    return Q(*raw(q, b))


def prev(q, n):
    x, y = int(q.numerator), int(q.denominator)
    d = pow(x, -1, y)
    d += y * ((n - d) // y)
    return Q((x * d - 1) // y, d)


def equal_intervals(n):
    z = quote(n, 2 * EPS)
    low = (2, DEN)
    spans = []
    total = 0
    while low[0] * DEN < 5000 * low[1]:
        total += 1
        u = raw(z, EPS)
        if u[0] * low[1] > low[0] * u[1]:
            a = Q(*low)
            b = min(Q(*u), R8)
            spans.append([frame((a, a)), frame((b, b)), str(z)])
        low = raw(z, 0)
        z = prev(z, n)
    assert z == quote(n, R8) or Q(*low) > R8 and prev(quote(n, R8), n) == z
    return total, spans


def far(q, a, d, i, leader):
    # Test the adjusted magnitudes on the actual job at the two enclosing heights.
    U = jobs()[18]
    ranks = []
    for h in radius(i, q, a, d):
        Z = [
            abs(x + h * (y + q * z * (1 - {8: a, i: d}.get(j, 0))))
            for j, (x, y, z) in enumerate(U)
        ]
        A = sorted(range(22), key=Z.__getitem__, reverse=True)
        B = sorted([abs(x + h * y) for x, y, z in U], reverse=True)
        assert A[0] == 8 and A[4] == leader
        ranks.append(Z[A[4]] * B[0] < B[4] * Z[A[0]])
    assert ranks == [True, False]


def row(n):
    y = quote(n, 0, EPS)
    x = quote(n, 2 * EPS, EPS)
    z = quote(n, 2 * EPS)
    assert x < y <= z and quote(n, 0, 0, EPS) >= y
    assert radius(20, z, 2 * EPS, R20)[1] < radius(20, y, 0, R20)[0]
    fall = None
    if y < z:
        d = onset(z, 0)
        assert prev(z, n) == y and 2 * EPS < d < 3 * EPS
        assert radius(20, z, d, R20)[0] > radius(20, x, 0, R20)[1]
        fall = frame((d, d))
    V = jobs()[18]
    S = []
    for q, a in (
        (x, 2 * EPS),
        (z, 2 * EPS),
        (quote(n, R8, EPS), R8),
        (quote(n, R8), R8),
    ):
        S.append([str(q), str(a), frame(radius(20, q, a, R20))])
        far(q, a, R20, 20, 20)
    j = quote(n, EPS, EPS)
    k = quote(n, EPS)
    assert j < y <= k
    for i in (12, 20):

        def f(h, i=i):
            return (
                (budget(18, i, h, k, EPS) - budget(18, i, h, y, 0))
                * h
                * (V[9][0] + h * V[9][1])
            )

        values = [f(H), f(J), 4 * f((H + J) / 2) - f(H) - f(J)]
        assert all(w > 0 if k > y else w < 0 for w in values)
    labels = []
    for u, e in ((j, EPS), (k, EPS), (y, 0)):
        a, b = radius(20, u, e, R20)
        switch = frame((budget(18, 12, b, u, e), budget(18, 12, a, u, e)))
        assert 2 * EPS < budget(18, 12, b, u, e) < R12
        labels.append(
            [str(u), str(e), frame((a, b)), switch, frame(radius(12, u, e, R12))]
        )
        far(u, e, R12, 12, 12)
    return {
        "N": n,
        "8": [str(x), str(y), str(z), fall, equal_intervals(n), S],
        "12": [str(j), str(y), str(k), labels],
    }


def run(times, inputs):
    # The classes with both active rows and all remaining named pairs.
    pairs = list(combinations(range(22), 2))
    names = {}
    for i, j in pairs:
        g = tuple(h for h in (8, 9, 10, 12, 20) if h in (i, j))
        names[g] = names.get(g, 0) + 1
    assert guards()
    return {
        "guards": envelope(),
        "classes": sorted(names.items()),
        "rows": [row(n) for n in CAPS],
    }

"""Recover six ordered points from multiplicative triples via the six pentads.

All point identities are evaluated in characteristic zero.
"""

from fractions import Fraction as Q
from itertools import combinations
from math import gcd, lcm, prod

V = tuple(range(6))
TRIPLES = tuple(combinations(V, 3))
EDGES = tuple(combinations(V, 2))


def matchings(v):
    if not v:
        yield ()
        return
    a, *others = v
    for b in others:
        for rest in matchings(tuple(i for i in others if i != b)):
            yield ((a, b),) + rest


M = tuple(matchings(V))
P = tuple(
    a for a in combinations(range(15), 5) if len({e for i in a for e in M[i]}) == 15
)
OUT = tuple(tuple(i for i, p in enumerate(P) if j in p) for j in range(15))


def dot(v, w):
    return sum(a * b for a, b in zip(v, w, strict=True))


def det(rows):
    if not rows:
        return 1
    return sum(
        (-1) ** i * a * det([row[:i] + row[i + 1 :] for row in rows[1:]])
        for i, a in enumerate(rows[0])
        if a
    )


def oriented(m, t):
    v = [x for e in m for x in e]
    s = (-1) ** sum(a > b for i, a in enumerate(v) for b in v[i + 1 :])
    return s * prod((a in t) - (b in t) for a, b in m)


Z = tuple(tuple(oriented(m, t) for m in M) for t in TRIPLES)
H = tuple(tuple(sum(z[j] for j in p) // 2 for p in P) for z in Z)
PSI = {
    t: tuple(i for i, h in enumerate(row) if h == 1)
    for t, row in zip(TRIPLES, H, strict=True)
}
BACK = {a: t for t, a in PSI.items()}


def outer(e):
    return tuple(OUT[j] for j, m in enumerate(M) if e in m)


def normal(v):
    scale = lcm(*(x.denominator for x in v))
    a = tuple(int(x * scale) for x in v)
    d = gcd(*a)
    assert d > 0
    return tuple(x // d for x in a)


def chart(g):
    a, b, c, d, e = map(Q, g)
    u = (
        a,
        b,
        c,
        d,
        1 / a / b / e,
        1 / c / d / e,
        b * d * e,
        a * c * e,
        e,
        1 / a / b / c / d / e,
    )
    t = {}
    for pair, y in zip(
        ("24", "25", "34", "35", "12", "13", "14", "15", "23", "45"), u, strict=True
    ):
        i = tuple(map(int, "0" + pair))
        t[i] = y
        t[tuple(j for j in V if j not in i)] = 1 / y
    for n in range(3):
        for face in combinations(V, n):
            assert prod(u for s, u in t.items() if set(face) <= set(s)) == 1
    return t


def branch(t):
    r = [Q(1)]
    for i in V[1:]:
        ratios = {
            t[BACK[tuple(sorted((i,) + h))]] / t[BACK[(0,) + h]]
            for h in combinations([j for j in V if j not in (0, i)], 2)
        }
        assert len(ratios) == 1
        r.append(ratios.pop())
    d = {t[s] / prod(r[i] for i in PSI[s]) for s in TRIPLES}
    assert len(d) == 1
    d = d.pop()
    assert d * d * prod(r) == 1
    return tuple(r), d


def additive(t):
    return tuple(
        sum(u for s, u in t.items() if j in s) - sum(t.values()) / 2 for j in V
    )


def polar(x):
    return tuple(i * i - Q(sum(k * k for k in x), 6) for i in x)


def quartic(v):
    return dot(v, v) ** 2 - 4 * sum(x**4 for x in v)


def normal_quartic(v):
    d = Q(dot(v, v), 4)
    a = Q(sum(x**3 for x in v), 6)
    return tuple(x**3 - d * x - a for x in v)


def quadratic(y, z):
    return (
        2 * dot(y, y) * dot(z, z)
        + 4 * dot(y, z) ** 2
        - 24 * sum(a * a * b * b for a, b in zip(y, z, strict=True))
    )


def node(m, x):
    sums = [x[i] + x[j] for i, j in m]
    a = [0] * 6
    for k, (i, j) in enumerate(m):
        a[i] = a[j] = sums[(k + 1) % 3] - sums[k - 1]
    return tuple(a)


def ratio(r, a, b, c, d):
    return Q((r[a] - r[c]) * (r[b] - r[d]), (r[a] - r[d]) * (r[b] - r[c]))


def projected(y, nodes, i):
    others = [j for j in V if i != j]
    u = {j: nodes[OUT.index(tuple(sorted((i, j))))] for j in others}

    def bracket(k, j, pick):
        return det([[v[l] for l in pick] for v in (y, u[k], u[j])])

    pick = next(s for s in TRIPLES if bracket(*others[:2], s))
    out = {}
    for a, b, c, d in combinations(others, 4):
        out[a, b, c, d] = Q(
            bracket(a, c, pick) * bracket(b, d, pick),
            bracket(a, d, pick) * bracket(b, c, pick),
        )
    return out


def check(g):
    t = chart(g)
    r, d = branch(t)
    X = additive(t)
    x = normal(X)
    assert sum(x) == sum(v**3 for v in x) == 0
    for e in EDGES:
        i, j = e
        assert abs(X[i] + X[j]) == abs(d * prod(r[a] - r[b] for a, b in outer(e)))
    e5 = sum(prod(x[j] for j in V if j != i) for i in V)
    assert e5 and all(prod(x[i] + x[j] for j in V if j != i) == e5 for i in V)
    y = polar(x)
    assert quartic(y) == 0 and dot(x, y) == sum(y) == 0
    assert normal_quartic(y) == tuple(e5 * v for v in x)
    nodes = [node(m, x) for m in M]
    for m, z in zip(M, nodes, strict=True):
        assert not any(normal_quartic(z))
        assert dot(z, x) == sum(z) == quartic(z) == 0
        assert quadratic(y, z) == -36 * prod(x[i] + x[j] for i, j in m) ** 2
    for i in V:
        for h, a in projected(y, nodes, i).items():
            assert ratio(r, *h) == a, (h, a, ratio(r, *h))
    return x, normal(y), r


def signed(v):
    return (-1) ** sum(a > b for h, a in enumerate(v) for b in v[h + 1 :])


def incidence():
    from sympy import ZZ, Matrix, eye, ones
    from sympy.matrices.normalforms import smith_normal_form

    def smith(a):
        return [abs(int(x)) for x in smith_normal_form(a, domain=ZZ).diagonal() if x]

    assert len(M) == 15 and len(P) == 6 and set(OUT) == set(EDGES)
    assert set(PSI.values()) == set(TRIPLES)
    assert all(
        len(set(M[i]) & set(M[j])) == (1 if set(OUT[i]).isdisjoint(OUT[j]) else 0)
        for i, j in combinations(range(15), 2)
    )
    z = Matrix(Z)
    a = Matrix(
        [
            [int(j != k and bool(set(m) & set(n))) for k, n in enumerate(M)]
            for j, m in enumerate(M)
        ]
    )
    c = Matrix([[int(i in p) for i in range(15)] for p in P])
    h = Matrix(H)
    assert a**2 == 3 * eye(15) - 2 * a + 3 * ones(15, 15)
    assert z.T * z == 6 * eye(15) - 6 * a + 2 * ones(15, 15)
    assert c.T * c == eye(15) + ones(15, 15) - a and c * c.T == 4 * eye(6) + ones(6, 6)
    assert h * 2 == z * c.T and h.T * h == 24 * eye(6) - 4 * ones(6, 6)
    assert h * h.T == z * z.T
    assert (z * z.T) * z == 24 * z
    assert smith(z) == [1] * 5
    assert all(abs(q) == 1 for row in H for q in row)
    for t, u in combinations(TRIPLES, 2):
        j = 3 - len(set(t) & set(u))
        assert 3 - len(set(PSI[t]) & set(PSI[u])) == {1: 2, 2: 1, 3: 3}[j]
    for e in EDGES:
        m = outer(e)
        assert sorted(i for edge in m for i in edge) == list(V)
        sign = signed([i for edge in m for i in edge])
        for t in TRIPLES:
            assert len(set(e) & set(t)) - 1 == -sign * prod(
                (a in PSI[t]) - (b in PSI[t]) for a, b in m
            )
    # A saturated basis of K taken from the noncrossing matchings.
    nc = [
        i
        for i, m in enumerate(M)
        if not any(j < k < l < t for (j, l), (k, t) in combinations(m, 2))
    ]
    frame = z[:, nc]
    assert len(nc) == 5 and smith(frame) == [1] * 5
    gram = frame.T * frame
    assert smith(gram) == [2, 6, 6, 6, 12]
    l = z.T * frame * gram.inv()
    assert smith(l.applyfunc(int)) == [1] * 5 and l == l.applyfunc(int)
    assert ((a + 3 * eye(15)) * l).is_zero_matrix
    assert smith((z * l).applyfunc(int)) == [2, 4, 4, 4, 12]
    assert smith(h) == [1, 2, 2, 2, 2]
    h0 = (h[:, :5] - h[:, 5:6] * ones(1, 5)) / 2
    assert h0 == h0.applyfunc(int)
    assert smith(h0.applyfunc(int)) == [1, 1, 1, 1, 3]
    assert z.T * h == 12 * c.T - 4 * ones(15, 6)
    return {
        "perfect_matchings": M,
        "pentads": P,
        "branch_pairs": OUT,
        "psi": [("".join(map(str, k)), "".join(map(str, v))) for k, v in PSI.items()],
        "gram": smith(gram),
        "integral_graph": smith((z * l).applyfunc(int)),
        "outer_columns": smith(h),
        "half_on_sum_zero": smith(h0.applyfunc(int)),
    }


def brackets(l, m, o):
    r = [(1, 0)] + [(s, 1) for s in (0, 1, l, m, o)]
    p = {}
    for e in EDGES:
        u = outer(e)
        k = signed([a for t in u for a in t])
        p[e] = k * prod(r[a][0] * r[b][1] - r[a][1] * r[b][0] for a, b in u)
    x = tuple(sum(z for e, z in p.items() if i in e) for i in V)
    return x, p


def certificate(l, m, o):
    """Polynomial interpolation certificate, each individual degree at most five."""
    x, p = brackets(l, m, o)
    assert sum(x) == sum(k**3 for k in x) == 0
    assert all(x[i] + x[j] == 4 * p[i, j] for i, j in EDGES)
    y = tuple(6 * a * a - dot(x, x) for a in x)
    n = {}
    for i in range(15):
        v = node(M[i], x)
        assert all(t % 4 == 0 for t in v)
        n[OUT[i]] = tuple(t // 4 for t in v)

    def four(u, v, w):
        return det([t[:4] for t in (y, n[u], n[v], n[w])])

    def D(i, j):
        return four((0, i), (0, j), (1, 2))

    assert four((0, 1), (0, 2), (0, 3)) == 0
    u = (m - l) * (o - l) * (o - m)
    h = x[4] - x[5]
    assert [D(1, 2), D(1, 3), D(2, 4), D(3, 4)] == [
        216 * h * u * q
        for q in (-u, (m - 1) * (o - 1) * (o - m), l * o * (o - l), -o * (o - 1))
    ]
    return h * u


def jacobian(g):
    from .strong import EDGES as E
    from .strong import B

    t = chart(g)
    u = tuple(t[tuple(map(int, "0" + e))] for e in E)
    j = [
        [
            sum(
                (y + 1 / y) * B[i][k]
                for i, (y, e) in enumerate(zip(u, E, strict=True))
                if c in e
            )
            for k in range(5)
        ]
        for c in "12345"
    ]
    assert det(j) == 0
    return det([r[:4] for r in j[:4]])


EXAMPLES = ((2, 3, 5, 7, 11), (2, 3, -4, -1, 1))


def run():
    from itertools import product as words

    graph = incidence()
    certs = [certificate(*a) for a in words(range(6), repeat=3)]
    assert len(certs) == 216 and any(certs)
    data = []
    for g in EXAMPLES:
        x, y, r = check(g)
        d = branch(chart(g))[1]
        l, m, o = [ratio(r, 0, 1, 2, j) for j in (3, 4, 5)]
        assert (l, m, o) == tuple(
            Q(-x[i] - x[j], x[k] + x[h])
            for (i, j, k, h) in ((3, 4, 2, 5), (1, 2, 0, 3), (0, 5, 1, 4))
        )
        q = jacobian(g)
        assert q
        data.append(
            {
                "g": g,
                "x": x,
                "y": y,
                "r": [str(z) for z in r],
                "d": str(d),
                "normalized_last_three": list(map(str, (l, m, o))),
                "jacobian_minor": str(q),
            }
        )
    return {"incidence": graph, "examples": data, "interpolation_points": len(certs)}

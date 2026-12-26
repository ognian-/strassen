"""Differentiated wheel entries, support equations and a candidate center."""

from fractions import Fraction as Q
from itertools import combinations

from ..fiftythree._bounds import D, I, band
from ..fiftythree._hessian import Jet

REF = list(
    map(
        Q,
        (
            ".2488636030294596413029952090542921607128708140620528372644793",
            ".2226273943892800516984338837565931904984346766568970959075973",
            ".375192211347677146084341470891108484415662777073568330083118",
            ".3018524160910108694675291174679743174351075572861211237171775",
            ".3163090386464637403218493885540348910659258107364013635937095",
            "2.398104279411226543749508207100063458084953871004209936606364",
            "-1.028761418570987217985464164923643359006608980161726957596633",
            ".7093938241070525134374790976728609810895960668806415203793655",
            ".4035613930278633516201462014025697845707649244725530944247893",
        ),
    )
)
PAIRS = tuple(combinations(range(4), 2))
RANGE = (Q("0.5095"), Q("0.5105"))
R = Q("0.51")
J = (Q("2.39796"), Q("2.39825"))
K = (Q("-1.0294"), Q("-1.0281"))
MINIMUM = Q("2.07590")
DELTA = Q(".0006")
SCALE = 2**36
Z = I.from_number(0)


def box(mode):
    a, b, c, d, e = REF[:5]
    params = (1, c, d, e) if mode else (a, b, a, b)
    return [[int((v - DELTA) * SCALE), int(min(v + DELTA, 1) * SCALE)] for v in params]


def order(mode):
    return [
        int(mode),
        int(J[0] * SCALE),
        int(J[1] * SCALE),
        int(K[0] * SCALE),
        int(K[1] * SCALE),
        int(MINIMUM * SCALE),
        *(q for h in box(mode) for q in h),
    ]


def variables(t):
    return [Jet.var(v, i, len(t)) for i, v in enumerate(t)]


def wheel(v):
    spokes = [0] * 4
    rims = {}
    for i, a in enumerate(v):
        h = (i + 1) % 4
        b = v[h]
        w = (a * b / (1 - a * b)).sqrt()
        spokes[i] += w * (1 - a)
        spokes[h] += w * (1 - b)
        rims[min(i, h), max(i, h)] = w * (1 - a) * (1 - b) / (a + b - 2 * a * b)
    total = sum(spokes)
    return [rims.get((i, h), 0) + spokes[i] * spokes[h] / total for i, h in PAIRS]


def components(v, mode):
    a, b, c, d, e, f = wheel(v)
    # cross, high internal, low internal
    return (b + c + d + e, f, a) if mode else (a + c + d + f, e, b)


def template(z):
    r = list(map(Q, ["1", "1.4", ".8", "1.3", ".51", ".73"]))
    r = [Jet.var(x, -1, 1) for x in r]
    r[4] = Jet.var(z, 0, 1)
    g = [[0] * 6 for _ in r]
    for v in ((0, 1, 4), (1, 5, 4), (1, 2, 5), (2, 3, 5), (3, 4, 5), (3, 0, 4)):
        a, b, c = v
        t = (r[a] * r[b] * r[c] / (r[a] + r[b] + r[c])).sqrt()
        for i, k in combinations(v, 2):
            u = t / (r[i] + r[k])
            g[i][k] += u
            g[k][i] += u
    for j in (5, 4):
        s = sum(g[j][:j])
        for i, k in combinations(range(j), 2):
            u = g[i][j] * g[j][k] / s
            g[i][k] += u
            g[k][i] += u
    return [g[i][k] for i, k in PAIRS]


def moments(v):
    a, b, c, d, e, f = v
    return (a + c + d + f, e, b)


def obj(q, j, k):
    return q[0] + q[1] * j + q[2] * k


def equations(p, target):
    a, b = variables(p[:2])
    c, d, e = variables(p[2:5])
    A = components((a, b, a, b), 0)
    B = components((c * 0 + 1, c, d, e), 1)
    j, k, r, s = p[5:]
    x, y = obj(A, j, k), obj(B, j, k)
    values = [*x.b, *y.b, x.a - y.a]
    rows = []
    for h in range(2):
        rows.append([*x.c[h], Z, Z, Z, A[1].b[h], A[2].b[h], Z, Z])
    for h in range(3):
        rows.append([Z, Z, *y.c[h], B[1].b[h], B[2].b[h], Z, Z])
    rows.append([*x.b, *[-v for v in y.b], A[1].a - B[1].a, A[2].a - B[2].a, Z, Z])
    for u, v, w in zip(A, B, moments(target), strict=True):
        values.append(u.a * r + v.a * s - w.a)
        rows.append([*(l * r for l in u.b), *(l * s for l in v.b), Z, Z, u.a, v.a])
    return values, rows


def inverse_approx(rows):
    # A proposal only. The interval residual verifies invertibility.
    mat = [
        [Q(v.l + v.h, 2 * D) for v in row] + [Q(i == k) for k in range(9)]
        for i, row in enumerate(rows)
    ]
    for i in range(len(rows)):
        assert mat[i][i]
        mat[i] = [h / mat[i][i] for h in mat[i]]
        for k, r in enumerate(mat):
            if k != i:
                mat[k] = [x - r[i] * y for x, y in zip(r, mat[i], strict=True)]
    return [[I.from_number(v) for v in row[9:]] for row in mat]


def dot(u, v):
    return sum(i * j for i, j in zip(u, v, strict=True))


def mm(A, B):
    return [[dot(u, v) for v in zip(*B, strict=True)] for u in A]


def mv(A, y):
    return [dot(row, y) for row in A]


def hessian(B, t=0):
    # LDL pivots of -H on the free face.
    n = len(B)
    A = [[-B[i][k] for k in range(t, n)] for i in range(t, n)]
    piv = []
    while A:
        a = A[0][0]
        if a.l <= 0:
            return None
        piv.append(a.l * 10**10 // D)
        A = [
            [u - v * r[0] / a for u, v in zip(r[1:], A[0][1:], strict=True)]
            for r in A[1:]
        ]
    return piv


def local(mode, box):
    params = [band(Q(l, SCALE), Q(h, SCALE)) for l, h in box]
    J0 = band(*J)
    K0 = band(*K)
    f = obj(components(variables(params), mode), J0, K0)
    return hessian(f.c, mode), f.b[0].report()


def midpoint(t):
    return [Q(v.l + v.h, 2 * D) for v in t]


def newton(q, r):
    t = template(r)
    for _ in range(5):
        h, A = equations(list(map(I.from_number, q)), t)
        d = midpoint(mv(inverse_approx(A), h))
        q = [a - b for a, b in zip(q, d, strict=True)]
    return q


def certify(q, r, delta, radii):
    p = list(map(I.from_number, q))
    full = band(r - delta, r + delta)
    target = template(full)
    h, M = equations(p, template(r))
    C = inverse_approx(M)
    X = [band(a - b, a + b) for a, b in zip(q, radii, strict=True)]
    _, A = equations(X, target)
    W = mm(C, A)
    drift = mv(C, [Z] * 6 + [v.b[0] for v in moments(target)])
    # Precondition before expanding the uncertain target displacement.
    distance = []
    for i, (row, v, z) in enumerate(zip(W, mv(C, h), drift, strict=True)):
        err = v.absmax() + z.absmax() * delta
        contraction = sum(
            (t - int(i == k)).absmax() * radii[k] for k, t in enumerate(row)
        )
        distance.append(int((err + contraction) * 10**12 // (D * radii[i])))
    assert max(distance) < 10**12, distance
    return X, target, max(distance)


def decompose(X, target, precision=14):
    a, b, c, d, e, j, k, r, s = X
    one = I.from_number(1)
    A = wheel((a, b, a, b))
    B = wheel((one, c, d, e))
    assert B[0].l == B[0].h == B[1].l == B[1].h == B[2].l == B[2].h == 0
    m, n = B[3:5]
    assert (m - n).l > 0 and n.l > 0
    x, y = variables((a, b))
    h = obj(components((x, y, x, y), 0), j, k)
    i, l = map(I.from_number, midpoint((a, b)))
    cost = obj(components((i, l, i, l), 0), j, k) + dot(h.b, (a - i, b - l))
    values = [v.a for v in target]
    slope = [v.b[0] for v in target]
    scale = 1 / (r + s)
    rate = -scale * obj(moments(slope), j, k) / obj(moments(values), j, k)
    weights = [r * scale]
    for i, z in ((0, 2), (3, 5)):
        for t, h in ((i, z), (z, i)):
            u = values[t] - r * A[t]
            v = values[h] - r * A[h]
            weights.append(scale * (m * u - n * v) / (m * m - n * n))
    assert min(v.l for v in weights) > 0 and rate.h < 0
    assert (cost - MINIMUM).l > 0 and r.l > 0 and s.l > 0
    for i, L, G in ((0, (a, b, a, b), box(0)), (1, (one, c, d, e), box(1))):
        for h, (v, (l, u)) in enumerate(zip(L, G, strict=True)):
            assert v.l * SCALE > l * D and (
                v.h * SCALE < u * D or (i and not h and v.h == D)
            )
    bounds = order(0)
    for v, z, q in ((j, 2, J), (k, 4, K)):
        assert v.inside(*q)
        assert v.l * SCALE > bounds[z - 1] * D and v.h * SCALE < bounds[z] * D

    def report(h):
        return [v.report(precision) for v in h]

    return {
        "unknowns": report(X),
        "A": report(A),
        "B": report(B),
        "weights": report(weights),
        "support": cost.report(precision),
        "scale": scale.report(precision),
        "derivative": rate.report(precision),
    }


def piece(r, delta, point=False):
    if point:
        assert delta == 0
        q = newton(REF, r)
        radii = [Q(1, 10**58)] * 9
    else:
        q = newton(REF, r)
        radii = [
            Q(v, 10**6) * 2000 * delta
            for v in (120, 110, 20, 20, 20, 200, 720, 120, 200)
        ]
    X, T, contraction = certify(q, r, delta, radii)
    P = decompose(X, T, 46 if point else 14)
    P["address"] = [str(r - delta), str(r + delta)]
    P["contraction"] = contraction
    return P

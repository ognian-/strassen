"""Continue a real two-origin jump through an ellipse tangent up to coalescence."""

from fractions import Fraction as Q
from functools import cache
from itertools import product

from ..fiftyfive._proofbox import D, band, certify, improve, inverse, mm, mv, num
from ..fiftyfour._parametric import (
    Dual,
    active,
    alpha,
    beta,
    other,
    project,
    root,
    test,
)
from ..fiftyseven import movement_pascal as old
from ..fiftyseven.movement import read


def charts(m, n, w, kind):
    E = active(m, n, w, "E")
    Z, P, R, S, H, K, _ = E["U"]
    A = E["A"]
    q = m + w
    x, t, c = E["B"]
    L = H
    if kind == "T":
        r = alpha(R)
        ratio = 5 + 2 * root(m * 0 + 6)
        b = (1 + ratio) * r
        x = 2 * beta(R) / (b + root(b**2 - 4 * ratio * beta(R)))
        t = ratio * x
        c = other(x, P)
        a = ((3 * (1 - x * t) / (x + t)) ** 2 - 1) / 2
        L = project(a, 0)
    B = x, t, c

    def rate(U):
        f, g = U
        return g / ((f - A[0]) * (f - x))

    def end(X):
        y, z, _ = X
        return 9 * (1 - y * z) ** 2 - (2 * q + 1) * (y + z) ** 2

    diff = rate(R) * (A[2] - alpha(S)) + rate(P) * (t - alpha(S))
    return (
        (
            E["root"],
            diff,
            end(A),
            end(B),
            A[0] - x,
            12 * A[0] * A[1] - (A[0] + A[1]) ** 2,
        ),
        A,
        B,
        (Z, P, R, S, L, K),
    )


def system(X, kind, keys):
    m, n, w = X
    a = charts(Dual(m, 1), Dual(n, 0, 1), Dual(w), kind)[0]
    b = charts(Dual(m), Dual(n), Dual(w, 1), kind)[0]
    return [a[i].a for i in keys], [[a[i].n, a[i].w, b[i].n] for i in keys]


@cache
def proposal(m, kind):
    a = float(m)
    y, z = 31.575 + 0.47 * (a - 27), 5.595 + 0.085 * (a - 27)
    h = 1e-5

    def f(t, u):
        return charts(a, t, u, kind)[0][:2]

    for _ in range(4):
        u, v = f(y, z)
        p, q = f(y + h, z)
        r, s = f(y, z + h)
        p, q, r, s = p - u, q - v, r - u, s - v
        d = h / (p * s - q * r)
        y -= d * (s * u - r * v)
        z -= d * (p * v - q * u)
    return tuple(Q(round(t * 10**10), 10**10) for t in (y, z))


def isolate(kind, k, m):
    def f(X):
        return system(X, kind, (0, 1, k))

    m = Q(m)
    center = improve([m, *proposal(m, kind)], f, 6)
    return center, certify(center, f, Q("1e-30"))


@cache
def residual(m, kind):
    return charts(num(m), *map(num, proposal(m, kind)), kind)[0]


def guards(X, A, B, U):
    m, n, w = X
    xa, ta, ca = A
    xb, tb, cb = B
    Z, P, R, S, L, K = U
    z, p, r, s, l = map(alpha, (Z, P, R, S, L))
    q = m + w
    lo, hi = other(p, S), other(z, R)
    guard = {
        "order": [tb - r, s - ta, xb, z - xa, cb - p, 1 - ca, p - s, r - z, r - l],
        "lens": [
            lo - z,
            s - hi,
            lo * z - beta(Z),
            p + hi * (p - 1) - beta(P),
            other(num(0), P) - other(r, S),
        ],
        "curvature": [test(alpha(T), s, W) for T, W in ((L, P), (R, P), (R, Z))],
        "outer": [test(other(r, L), other(r, S), P), other(s, R) - z],
        "midpoint_div_gap2": [test(r, s, P) * (R[1] / ((r - xa) * (r - xb))) ** 2 / 4],
        "support": [],
        "lower": [],
        "larger": [],
    }

    def ratio(a, b):
        return ((2 * b + 1) / (2 * a + 1)).sqrt()

    for x, t, c in (A, B):
        d = (x + t) / (1 - x * t)
        e = (t + c) / (1 - t * c)
        guard["order"].extend((x, t - x, c - t, 1 - c))
        guard["support"].extend(
            [
                ratio(m, 0) - d / 3,
                d / 3 - ratio(m + n, 0),
                e / 3 - ratio(m, 0),
                test(t, c, project(m, 0)),
                test(x, t, K),
                ratio(q + n, n) - d * (q + 1) / (q - 1),
                e / (1 + 2 / (2 * n + 1)) - ratio(m + n + w, n + w),
                test(t, c, project(m + n + w, n + w)),
                n + (1 - m * 0) / 2 - ((2 * q + 3) * e) ** 2 / (2 * (2 * q + 1)),
            ]
        )
        guard["lower"].extend(
            -test(x, c, project(m + i * w + a * (n + b * w), h * (n + b * w)))
            for a, i, b, h in product(range(2), repeat=4)
            if (a, i, b, h) not in ((0, 0, 1, 1), (1, 1, 1, 0))
        )
        guard["larger"].append(
            1 - x * c - (x + c) * ratio(m, n + w) * (2 * m + 3) / (2 * (n + w) + 1)
        )
    # Avoid subtracting the two roots at the collision.
    guard["lower"].append(cb - z - (z - xb) * P[1] / (p - xa) ** 2)
    guard["smallroot"] = [
        (1 + (5 + 2 * num(6).sqrt())) * r - 2 * (5 + 2 * num(6).sqrt()) * xa
    ]
    return {k: min(t.l * 10**14 // D for t in values) for k, values in guard.items()}


def slab(m, d, kind):
    y, z = proposal(m, kind)
    X = [band(q - d, q + d) for q in (m, y, z)]
    T = charts(Dual(m), Dual(y, 1), Dual(z, 0, 1), kind)[0][:2]
    C = inverse([[t.n, t.w] for t in T])
    U, V = system(X, kind, (0, 1))[1]
    det = U[1] * V[2] - U[2] * V[1]
    if det.h >= 0 or U[2].h >= 0:
        return
    F = mm(C, [U[1:], V[1:]])
    contraction = [
        sum((x - int(j == i)).absmax() for j, x in enumerate(r))
        for i, r in enumerate(F)
    ]
    frac = max(
        (h.absmax() + w.absmax() * d) / d + t
        for h, w, t in zip(
            mv(C, [v.a for v in T]), mv(C, [U[0], V[0]]), contraction, strict=True
        )
    )
    if frac >= D:
        return
    rad = Q(1, 10**7)
    for t in (m - d, m, m + d):
        if any(
            abs(u - v) + rad >= d
            for u, v in zip(proposal(t, kind), (y, z), strict=True)
        ):
            return
        frac = max(
            frac,
            *[
                v.absmax() / rad + k
                for v, k in zip(mv(C, residual(t, kind)[:2]), contraction, strict=True)
            ],
        )
        if frac >= D:
            return
    dn = (U[2] * V[0] - U[0] * V[2]) / det
    dw = (U[0] * V[1] - U[1] * V[0]) / det
    if min(dn.l, dw.l) <= 0:
        return
    eq, A, B, P = charts(*X, kind)
    checks = guards(X, A, B, P)
    if min(checks.values()) <= 0:
        return
    if (U[2] - eq[4] * V[2]).h >= 0:
        return
    drifts = charts(*[Dual(x, j) for x, j in zip(X, [1, dn, dw], strict=True)], kind)[0]
    # Signed events suffice even on a box containing a zero.
    matches = []
    tight = None
    for i, cut in enumerate(CUTS, 2):
        sense = 1 if m + d < cut - Q("1e-14") else -1 if m - d > cut + Q("1e-14") else 0
        if sense and (sense * eq[i]).l > 0:
            matches.append(None)
            continue
        if sense and drifts[i].n.h >= 0:
            if tight is None:
                tight = charts(num(m), *[band(q - rad, q + rad) for q in (y, z)], kind)[
                    0
                ]
            if (sense * tight[i]).l > d * drifts[i].n.absmax():
                matches.append(None)
                continue
        if drifts[i].n.h >= 0:
            return
        matches.append(drifts[i].n.report(10)[1])
    if kind == "H":
        if tight is None:
            tight = charts(num(m), *[band(q - rad, q + rad) for q in (y, z)], kind)[0]
        checks["ellipse"] = int((tight[5].l - d * drifts[5].n.absmax()) * 10**14 // D)
        if checks["ellipse"] <= 0:
            return
    return [int(frac * 10**10 // D), checks, matches, dn.report(7), dw.report(7)]


CUTS = tuple(map(Q, ("27.975142885289024", "28.123459868464295", "30.72986525164789")))


def cover(a, b, n, kind, events):
    S = []

    def tile(m, d):
        q = slab(m, d, kind)
        if q:
            S.append([m, d, *q])
            return
        assert d > Q(1, 100000), (m, kind)
        tile(m - d / 2, d / 2)
        tile(m + d / 2, d / 2)

    d = (b - a) / (2 * n)
    for i in range(n):
        tile(a + (2 * i + 1) * d, d)
    for box in events:
        assert any(
            box[0].inside(m - d, m + d)
            and all(
                t.inside(u - d, u + d)
                for t, u in zip(box[1:], proposal(m, kind), strict=True)
            )
            for m, d, *rest in S
        )
    return {
        "interval": [str(a), str(b)],
        "kind": kind,
        "count": len(S),
        "contraction": max(s[2] for s in S),
        "guards": {k: min(s[3][k] for s in S) for k in S[0][3]},
        "near_contact": [
            max((s[4][j] for s in S if s[4][j] is not None), default=None)
            for j in range(3)
        ],
        "slopes": [[min(s[j][0] for s in S), max(s[j][1] for s in S)] for j in (5, 6)],
    }


def run(times, inputs):
    z = read("movement_pascal", 57)
    assert z["end"] == 27 and z["count"] == 401
    assert z["control"] == read("jumplens")["vertices"]
    assert read("jumplens")["events"] == read("trianglejoint", 55)
    assert proposal(Q(27), "H") == old.point(Q(27))
    iso = []
    boxes = []
    for j, k in enumerate(("H", "H", "T")):
        v, _ = isolate(k, j + 2, CUTS[j])
        c = [Q(round(q * 10**26), 10**26) for q in v]

        def F(X, k=k, j=j):
            return system(X, k, (0, 1, j + 2))

        box, t = certify(c, F, Q("1e-25"))
        assert box[0].inside(CUTS[j] - Q("1e-14"), CUTS[j] + Q("1e-14"))
        boxes.append(box)
        iso.append(
            {
                "event": j + 2,
                "coordinates": [x.report(23) for x in box],
                "contraction": t,
            }
        )
    first = cover(Q(27), Q("28.14"), 57, "H", boxes[:2])
    last = cover(Q("28.11"), Q("30.75"), 132, "T", boxes[1:])
    assert first["near_contact"][0] < 0 and first["near_contact"][1] < 0
    assert last["near_contact"][1] < 0 and last["near_contact"][2] < 0
    mismatch = []
    for m in (Q(28), Q("28.5"), Q(30)):
        X = [num(m), *[band(x - Q("1e-7"), x + Q("1e-7")) for x in proposal(m, "H")]]
        q, _A, B, _U = charts(*X, "H")
        F = 4 * B[0] * B[1] - (B[0] + B[1]) ** 2 / 3
        mismatch.append([str(m), q[2].report(8), q[3].report(8), F.report(11)])
    return {"cover": [first, last], "events": iso, "old_support": mismatch}

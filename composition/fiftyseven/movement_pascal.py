"""Right continuation of the two-origin jump after changing support."""

from fractions import Fraction as Q
from functools import cache

from ..fiftysix import jumplens as J
from .movement import read


def equations(m, n, w):
    return [J.active(m, n, w, "E")["root"], J.active(m, n, w, "H")["delta"]]


@cache
def point(m):
    # Proposals only. Strict inclusion below uses rational interval arithmetic.
    a = float(m)
    b, c = 26.6 + 0.58 * (a - 17.65), 4.67 + 0.12 * (a - 17.65)
    h = 1e-5
    for _ in range(4):
        u, v = equations(a, b, c)
        p, q = equations(a, b + h, c)
        r, s = equations(a, b, c + h)
        p, q, r, s = p - u, q - v, r - u, s - v
        z = h / (p * s - q * r)
        b -= z * (s * u - r * v)
        c -= z * (p * v - q * u)
    return tuple(Q(round(t * 10**10), 10**10) for t in (b, c))


@cache
def residual(m):
    return equations(J.num(m), *map(J.num, point(m)))


def slab(m, d):
    y, z = point(m)
    X = [J.band(q - d, q + d) for q in (m, y, z)]
    T = equations(J.Dual(m), J.Dual(y, 1), J.Dual(z, 0, 1))
    C = J.inverse([[t.n, t.w] for t in T])
    U, V = [J.source.system(X, k, key)[1] for k, key in (("E", "root"), ("H", "delta"))]
    det = U[1] * V[2] - U[2] * V[1]
    if det.h >= 0 or U[2].h >= 0:
        return
    F = J.mm(C, [U[1:], V[1:]])
    contraction = [
        sum((x - int(j == i)).absmax() for j, x in enumerate(r))
        for i, r in enumerate(F)
    ]
    # Include parameter drift and center residual in every image.
    frac = max(
        (h.absmax() + w.absmax() * d) / d + t
        for h, w, t in zip(
            J.mv(C, [v.a for v in T]), J.mv(C, [U[0], V[0]]), contraction, strict=True
        )
    )
    if frac >= J.D:
        return
    rad = Q(1, 10**7)
    for t in (m - d, m, m + d):
        if any(abs(u - v) + rad >= d for u, v in zip(point(t), (y, z), strict=True)):
            return
        frac = max(
            frac,
            *[
                v.absmax() / rad + k
                for v, k in zip(J.mv(C, residual(t)), contraction, strict=True)
            ],
        )
        if frac >= J.D:
            return
    dn = (U[2] * V[0] - U[0] * V[2]) / det
    dw = (U[0] * V[1] - U[1] * V[0]) / det
    E = J.active(*X, "E")
    H = J.active(*X, "H")
    # lens tests the second candidate's left support in slot 5. Retain
    # the switched-out endpoint separately on both triangles.
    Z, P, R, S, L, K, A = H["U"]
    assert A == L
    H["U"] = (Z, P, R, S, L, A, A)
    guards = J.lens(X, E, H)
    Hwidth = U[2] + (H["B"][0] - E["A"][0]) * V[2]
    items = [dn, dw, -E["endpoint"], -Hwidth, J.test(*E["A"][:2], K)]
    guards["switched"] = min(i.l * 10**14 // J.D for i in items)
    if min(guards.values()) <= 0:
        return
    delta = J.active(*[J.Dual(x, y) for x, y in zip(X, [1, dn, dw], strict=True)], "H")[
        "opposite"
    ]
    center = J.active(J.num(m), *[J.band(q - rad, q + rad) for q in (y, z)], "H")[
        "opposite"
    ]
    if delta.n.l <= 0 and center.l <= d * delta.n.absmax():
        return
    return [
        m,
        d,
        int(frac * 10**10 // J.D),
        guards,
        dn.report(7),
        dw.report(7),
        delta.n.report(10),
    ]


def run(times, inputs):
    old = read("jumplens")
    assert old["events"] == read("trianglejoint", 55)
    assert sum(i["count"] for i in old["cover"]) == 1537
    ns = old["events"]["old"][1]
    assert J.band(*[Q(x, 10**40) for x in ns]).inside(
        J.proposal(16)[0] - Q("1e-7"), J.proposal(16)[0] + Q("1e-7")
    )
    box = [
        J.band(*[Q(x, 10**36) for x in e])
        for e in old["events"]["centers"][1]["center"]
    ]
    allrows = []

    def tile(m, d):
        t = slab(m, d)
        if t:
            allrows.append(t)
            return
        assert d > Q(1, 10000), m
        tile(m - d / 2, d / 2)
        tile(m + d / 2, d / 2)

    for a, b, n in (
        (Q("17.6495"), Q("17.6505"), 1),
        (Q("17.6505"), Q("17.66"), 8),
        (Q("17.66"), Q("17.70"), 8),
        (Q("17.70"), Q("17.9"), 16),
        (Q("17.9"), Q("27"), 364),
    ):
        d = (b - a) / (2 * n)
        for i in range(n):
            tile(a + (2 * i + 1) * d, d)
    m, d = allrows[0][:2]
    assert allrows[0][-1][0] > 0
    assert all(z.inside(x - d, x + d) for z, x in zip(box, [m, *point(m)], strict=True))
    return {
        "control": old["vertices"],
        "count": len(allrows),
        "start": str(m - d),
        "end": 27,
        "least_radius": str(min(t[1] for t in allrows)),
        "first_rate": allrows[0][-1],
        "contraction": max(t[2] for t in allrows),
        "guards": {k: min(t[3][k] for t in allrows) for k in allrows[0][3]},
        "slopes": [
            [min(t[i][0] for t in allrows), max(t[i][1] for t in allrows)]
            for i in (4, 5)
        ],
        "endpoints": [
            [str(m), *map(str, point(m))]
            for m in (Q("17.65"), Q("17.7"), 18, 19, 20, 22, 25, 27)
        ],
    }

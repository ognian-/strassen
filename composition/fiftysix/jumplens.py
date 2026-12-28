"""Global jump on the two-origin strip, including both endpoint coincidences."""

from fractions import Fraction as Q
from functools import cache
from itertools import product

from ..fiftyfive import trianglejoint as source
from ..fiftyfive._proofbox import inverse, num
from ..fiftyfour._parametric import Dual, active, alpha, beta, other, project, test
from ..fiftyfour._support import mm, mv
from ..fiftyfour.common import past
from ..fiftythree._bounds import D, band


def values(m, n, w):
    return [active(m, n, w, "E")["root"], active(m, n, w, "J")["delta"]]


@cache
def proposal(m):
    # Approximate centers only. Both adjacent slabs test a common endpoint box.
    x = float(m)
    y, z = 21.8 + 0.65 * (x - 10), 3.7 + 0.135 * (x - 10)
    d = 1e-5
    for _ in range(4):
        a, b = values(x, y, z)
        c, e = values(x, y + d, z)
        h, k = values(x, y, z + d)
        c, e, h, k = c - a, e - b, h - a, k - b
        t = c * k - e * h
        y -= d * (a * k - b * h) / t
        z -= d * (b * c - a * e) / t
    return tuple(Q(round(v * 10**10), 10**10) for v in (y, z))


def lens(X, E, J):
    m, n, w = X
    Z, P, R, S, H, L, _ = J["U"]
    xa, ta, ca = E["A"]
    xb, tb, cb = J["B"]
    z, p, r, s, l = map(alpha, (Z, P, R, S, L))
    lo, hi = other(p, S), other(z, R)
    g = {
        "order": [
            xa - xb,
            tb - r,
            s - ta,
            xb,
            z - xa,
            cb - p,
            1 - ca,
            p - s,
            r - z,
            r - l,
        ],
        # Derive tA>tB from xA>xB and the strict increase of f_R.
        "lens": [
            lo - z,
            s - hi,
            lo * z - beta(Z),
            p + hi * (p - 1) - beta(P),
            other(num(0), P) - other(r, S),
        ],
        "curvature": [test(alpha(T), s, W) for T, W in ((L, P), (R, P), (R, Z))],
        "outer": [test(other(r, L), other(r, S), P), other(s, R) - z],
        "zero": [test(xa, ta, H), test(xa, ta, L), -J["endpoint"]],
        "R": [],
        "shift": [],
        "lower": [],
        "larger": [],
    }

    def ratio(a, b):
        return ((2 * b + 1) / (2 * a + 1)).sqrt()

    q = m + w
    for V in [E, J]:
        x, t, c = V["T"]
        d = (x + t) / (1 - x * t)
        e = (t + c) / (1 - t * c)
        g["order"].extend((x, t - x, c - t, 1 - c))
        g["zero"].extend(
            (
                ratio(q, 0) - d / 3,
                d / 3 - ratio(m + n, 0),
                e / 3 - ratio(m, 0),
                test(t, c, project(m, 0)),
            )
        )
        g["R"].append(ratio(q + n, n) - d * (q + 1) / (q - 1))
        g["shift"].extend(
            (
                e / (1 + 2 / (2 * n + 1)) - ratio(m + n + w, n + w),
                test(t, c, project(m + n + w, n + w)),
            )
        )
        g["lower"].extend(
            -test(x, c, project(m + i * w + a * (n + b * w), h * (n + b * w)))
            for a, i, b, h in product(range(2), repeat=4)
            if (a, i, b, h) != (0, 0, 1, 1) and (V is J or (a, i, b, h) != (1, 1, 1, 0))
        )
        g["larger"].append(
            1 - x * c - (x + c) * ratio(m, n + w) * (2 * m + 3) / (2 * (n + w) + 1)
        )
    # Halfway in the common concave quadratic. Both roots are known.
    gap = (xa - xb) * R[1] / ((r - xa) * (r - xb))
    g["midpoint"] = [test(r, s, P) * gap**2 / 4]
    return {k: min(x.l * 10**14 // D for x in G) for k, G in g.items()}


@cache
def residual(m):
    return values(num(m), *map(num, proposal(m)))


def slab(m, d):
    p = proposal(m)
    X = [band(t - d, t + d) for t in (m, *p)]
    T = values(Dual(m), Dual(p[0], 1), Dual(p[1], 0, 1))
    C = inverse([[t.n, t.w] for t in T])
    U, V = [source.system(X, k, key)[1] for k, key in (("E", "root"), ("J", "delta"))]
    det = U[1] * V[2] - U[2] * V[1]
    if det.h >= 0 or U[2].h >= 0:
        return
    A = mm(C, [U[1:], V[1:]])
    contraction = [
        sum((x - int(j == i)).absmax() for j, x in enumerate(r))
        for i, r in enumerate(A)
    ]
    drift = mv(C, [U[0], V[0]])
    frac = max(
        (h.absmax() + w.absmax() * d) / d + t
        for h, w, t in zip(mv(C, [v.a for v in T]), drift, contraction, strict=True)
    )
    if frac >= D:
        return
    rad = Q(1, 10**7)
    for t in (m - d, m, m + d):
        if any(abs(u - v) + rad >= d for u, v in zip(proposal(t), p, strict=True)):
            return
        frac = max(
            frac,
            *[
                v.absmax() / rad + k
                for v, k in zip(mv(C, residual(t)), contraction, strict=True)
            ],
        )
        if frac >= D:
            return
    dn = (U[2] * V[0] - U[0] * V[2]) / det
    dw = (U[0] * V[1] - U[1] * V[0]) / det
    if min(dn.l, dw.l) <= 0:
        return
    E = active(*X, "E")
    J = active(*X, "J")
    guards = lens(X, E, J)
    if min(guards.values()) <= 0:
        return
    # The J width derivative at a common root uses the exact divided difference.
    jwidth = U[2] + (J["B"][0] - E["A"][0]) * V[2]
    if jwidth.h >= 0:
        return
    rates = []
    for k, key, I, sign in [("E", "endpoint", E, -1), ("J", "opposite", J, 1)]:
        if (sign * I[key]).l > 0:
            rates.append(None)
            continue
        H = active(*[Dual(x, y) for x, y in zip(X, [1, dn, dw], strict=True)], k)[key]
        if H.n.h >= 0:
            return
        rates.append(H.n.report(10))
    return (int(frac * 10**10 // D), guards, dn.report(7), dw.report(7), rates)


def run(times, inputs):
    controls = source.run(times, inputs)
    assert controls == past(55, "trianglejoint")
    data = []
    for a, b in [(Q("10.2"), Q(11)), (Q(11), Q(16)), (Q(16), Q("17.65"))]:

        def tile(m, d):
            r = slab(m, d)
            if r is not None:
                return [(m, d, *r)]
            assert d > Q(1, 2**18), m
            return tile(m - d / 2, d / 2) + tile(m + d / 2, d / 2)

        T = []
        for i in range(100):
            T += tile(a + (b - a) * Q(2 * i + 1, 200), (b - a) / 200)
        for t in (11, 12, 14, 16, 17):
            if a <= t <= b:
                assert any(
                    abs(m - t) <= d
                    and all(
                        abs(x - y) + Q("1e-7") < d
                        for x, y in zip(proposal(m), proposal(t), strict=True)
                    )
                    for m, d, *rest in T
                )
                assert slab(Q(t), Q(1, 10000))
        for e in controls["centers"]:
            x = [band(Q(l, 10**36), Q(h, 10**36)) for l, h in e["center"]]
            if x[0].inside(a, b):
                assert any(
                    x[0].inside(m - d, m + d)
                    and all(
                        t.inside(u - d, u + d)
                        for t, u in zip(x[1:], proposal(m), strict=True)
                    )
                    for m, d, *rest in T
                )
        data.append(
            {
                "range": [str(a), str(b)],
                "count": len(T),
                "min_halfwidth": str(min(r[1] for r in T)),
                "contraction": max(r[2] for r in T),
                "guards": {k: min(r[3][k] for r in T) for k in T[0][3]},
                "slopes": [
                    [min(r[j][0] for r in T), max(r[j][1] for r in T)] for j in (4, 5)
                ],
                "largest_contact_drift": [
                    max((r[6][i][1] for r in T if r[6][i]), default=None)
                    for i in (0, 1)
                ],
            }
        )
    samples = []
    for m in (11, 12, 14, 16, 17):
        n, w = proposal(Q(m))
        samples.append([m, str(n), str(w)])
    ns = controls["old"][1]
    assert band(Q(ns[0], 10**40), Q(ns[1], 10**40)).inside(
        proposal(16)[0] - Q("1e-7"), proposal(16)[0] + Q("1e-7")
    )
    return {"cover": data, "vertices": samples, "events": controls}

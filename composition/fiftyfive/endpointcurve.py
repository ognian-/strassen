"""Follow the endpoint-contact curve and exclude other endpoint-jump intersections."""

from fractions import Fraction as Q
from functools import cache

from ..fiftyfour._parametric import Dual, active
from ..fiftyfour._support import mm, mv
from ..fiftythree._bounds import D, band
from ._proofbox import certify, improve, inverse, num
from .trianglejoint import system


def equations(m, x):
    n, w = x
    p = active(Dual(m), Dual(n, 1), Dual(w, 0, 1), "E")
    v = [p["root"], p["endpoint"]]
    return [t.a for t in v], [[t.n, t.w] for t in v]


@cache
def proposal(m):
    # Newton gives only proposals. All following bounds are enclosed.
    x = improve(
        [Q("21.66") + Q(".56") * (m - 10), Q("3.66") + Q(".15") * (m - 10)],
        lambda z: equations(m, z),
        3,
    )
    return tuple(x)


@cache
def isolate(m):
    p = proposal(m)
    return certify(p, lambda z: equations(m, z), Q("1e-8"))[0]


def check(m, delta):
    p = proposal(m)
    width = delta
    X = [band(m - delta, m + delta)] + [band(v - width, v + width) for v in p]
    f, B = equations(m, list(map(num, p)))
    C = inverse(B)
    (_, U), (_, V) = [system(X, "E", key) for key in ["root", "endpoint"]]
    A = [U[1:], V[1:]]
    drift = mv(C, [U[0], V[0]])
    frac = max(
        (h.absmax() + w.absmax() * delta) / width
        + sum((x - int(j == i)).absmax() for j, x in enumerate(r))
        for i, (r, h, w) in enumerate(zip(mm(C, A), mv(C, f), drift, strict=True))
    )
    if frac >= D:
        return
    det = U[1] * V[2] - U[2] * V[1]
    if det.l * det.h <= 0:
        return
    dn = (U[2] * V[0] - U[0] * V[2]) / det
    dw = (U[0] * V[1] - U[1] * V[0]) / det
    lo = [band(q - Q("1e-8"), q + Q("1e-8")) for q in p]
    p0 = active(num(m), *lo, "J")
    slopes = []
    for k in ("J", "H"):
        _, (a, b, c) = system(X, k, "delta")
        v = a + b * dn + c * dw
        slopes.append(v)
        if k == "J" and m < 11:
            if v.l <= 0:
                return
        elif k == "H" and m < 11:
            if active(*X, k)["opposite"].h >= 0:
                return
        elif active(num(m), *lo, k)["delta"].l - v.absmax() * delta <= 0:
            return
    if not all(
        q.inside(p[i] - width, p[i] + width)
        for t in (m - delta, m + delta)
        for i, q in enumerate(isolate(t))
    ):
        return
    # Ensure this midpoint too denotes the solution of the same contraction.
    assert all(q.inside(p[i] - width, p[i] + width) for i, q in enumerate(isolate(m)))
    return int(frac * 10**10 // D), slopes[0].report(12)[0], p0["delta"].report(12)


def run(times, inputs):
    # Interval adjoining tests identify a single continuous chart.
    data = []
    for a, b in [(10, 11), (11, 19)]:

        def tile(m, d):
            r = check(m, d)
            if r is not None:
                return [(m, d, *r)]
            assert d > Q(1, 2**18), m
            return tile(m - d / 2, d / 2) + tile(m + d / 2, d / 2)

        T = []
        for i in range(32 * (b - a)):
            T += tile(a + Q(2 * i + 1, 64), Q(1, 64))
        data.append(
            [
                a,
                b,
                len(T),
                max(t[2] for t in T),
                min(t[3] for t in T),
                str(min(t[1] for t in T)),
            ]
        )
    values = []
    for i in [10, 11, 16, 19]:
        z = isolate(Q(i))
        values.append(
            [i, [q.report(7) for q in z], active(num(i), *z, "J")["delta"].report(10)]
        )
    return {"cover": data, "values": values}

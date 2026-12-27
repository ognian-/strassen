"""Coincidence and transversal separation of contacts on the two-origin Pascal surface."""

from fractions import Fraction as Q
from itertools import product

from ..fiftyfour._parametric import (
    EVENTS,
    Dual,
    active,
    alpha,
    beta,
    other,
    project,
    switch,
    test,
)
from ..fiftythree._bounds import D, band
from ._proofbox import certify, improve, num

ORIGINS = (
    ("endpoint", ["10.20018488", "21.7887408", "3.69888552"]),
    ("opposite", ["17.64981895", "26.60285284", "4.67754423"]),
)


def system(X, kind, name="root"):
    m, n, w = X
    a = active(Dual(m, 1), Dual(n, 0, 1), Dual(w), kind)
    b = active(Dual(m), Dual(n), Dual(w, 1), kind)
    return a[name].a, [a[name].n, a[name].w, b[name].n]


def event(X, which):
    rows = [
        system(X, "E"),
        system(X, "J"),
        system(X, "E" if which == "endpoint" else "J", which),
    ]
    return [t[0] for t in rows], [r[1] for r in rows]


def guards(X, kind, k, first):
    """Check all strict inequalities, reserving explicitly changing signs."""
    m, n, w = X
    V = active(m, n, w, kind)
    Y = active(m, n, w, k)
    q = V["q"]
    Z, P, R, S, H, J, _ = V["U"]
    L = Y["U"][-1]
    x, t, c = V["T"]
    xa, ta, ca = V["A"]
    xb, tb, cb = Y["B"]
    z, p, r, s, _h, _j, l = map(alpha, (Z, P, R, S, H, J, L))
    lo, hi = other(p, S), other(z, R)
    g = {}
    g["order"] = [
        x,
        t - x,
        c - t,
        1 - c,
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
        ta - tb,
    ]
    g["lens"] = [
        lo - z,
        s - hi,
        lo * z - beta(Z),
        p + hi * (p - 1) - beta(P),
        other(num(0), P) - other(r, S),
    ]
    g["concave"] = [test(alpha(T), s, W) for T, W in ((L, P), (R, P), (R, Z))]
    g["middle"] = [
        test(other(r, L), other(r, S), P),
        other(s, R) - z,
        test(other((ta + tb) / 2, R), other((ta + tb) / 2, S), P),
    ]
    d = (x + t) / (1 - x * t)
    e = (t + c) / (1 - t * c)

    def ratio(a, b):
        return ((2 * b + 1) / (2 * a + 1)).sqrt()

    g["zero"] = [
        ratio(q, 0) - d / 3,
        d / 3 - ratio(m + n, 0),
        e / 3 - ratio(m, 0),
        test(t, c, project(m, 0)),
    ]
    assert (w - V["endpoint"]).l > 0
    if kind in "EI":
        g["zero"] += [test(x, t, H), test(x, t, J)]
    if not first or kind == "J":
        g["zero"].append(-V["endpoint"])
    if first and kind == "J":
        g["zero"].append(V["opposite"])
    g["R"] = [ratio(q + n, n) - d * (q + 1) / (q - 1)]
    g["shift"] = [
        e / (1 + 2 / (2 * n + 1)) - ratio(m + n + w, n + w),
        test(t, c, project(m + n + w, n + w)),
    ]
    g["lower"] = [
        -test(x, c, project(m + i * w + a * (n + b * w), h * (n + b * w)))
        for a, i, b, h in product(range(2), repeat=4)
        if (a, i, b, h) != (0, 0, 1, 1)
        and (kind in "JH" or (a, i, b, h) != (1, 1, 1, 0))
    ]
    g["larger"] = [
        1 - x * c - (x + c) * ratio(m, n + w) * (2 * m + 3) / (2 * (n + w) + 1)
    ]
    assert min(v.l for U in g.values() for v in U) > 0, (
        kind,
        k,
        {s: min(x.l / D for x in t) for s, t in g.items()},
    )
    return {s: min(v.l * 10**14 // D for v in U) for s, U in g.items()}


def slopes(X, k):
    _, (m, n, w) = system(X, k)
    assert w.h < 0 and n.h < 0
    return -m / w, -n / w


def branch(X, k, key):
    a, b = slopes(X, k)
    _, (p, q, r) = system(X, k, key)
    assert (q + r * b).l * (q + r * b).h > 0
    return -(p + r * a) / (q + r * b)


def certify_event(which, point):
    first = which == "endpoint"

    def F(X):
        return event(X, which)

    p = improve(list(map(Q, point)), F)
    root, k = certify(p, F, Q("1e-42"))
    # The common center lies inside a real box of distinct admissible sides.
    X = [band(t - Q("1e-9"), t + Q("1e-9")) for t in p]
    W = X[2]
    box = [band(t - Q("1e-11"), t + Q("1e-11")) for t in p[:2]]
    kinds = "IEJ" if first else "EJH"
    records = []
    for kind in kinds:
        for j in (0, 1):
            bound = num(Q((W.l, W.h)[j], D))
            assert ((1 - 2 * j) * active(*box, bound, kind)["root"]).l > 0
        a, b = slopes(X, kind)
        records.append(
            [
                kind,
                a.report(10),
                b.report(10),
                guards(X, kind, "J" if first else kind if kind in "JH" else "H", first),
            ]
        )
    if not first:
        guards(X, "E", "J", False)
    crossover = []
    for A, B in [("I", "J"), ("E", "J")] if first else [("E", "J"), ("E", "H")]:
        a, b = slopes(X, A)
        c, d = slopes(X, B)
        assert (d - b).l > 0
        slope = (a - c) / (d - b)
        side = branch(X, A if first else B, which)
        assert (slope - side).l > 0
        crossover.append([A, B, slope.report(8), side.report(8)])
    for name in "IE" if first else "JH":
        _, (a, b, c) = system(X, name, which)
        s = b + c * slopes(X, name)[1]
        assert (s if name == "H" else -s).l > 0
    if not first:
        a, b = slopes(X, "J")
        c, d = slopes(X, "H")
        assert (b - d).l > 0
    Y = active(*root, "E")
    V = active(*root, "J")
    return {
        "event": which,
        "contraction": k,
        "center": [q.report(36) for q in root],
        "A": [q.report(30) for q in Y["T"]],
        "B": [q.report(30) for q in V["T"]],
        "contacts": [s["endpoint"].report(24) for s in (Y, V)],
        "branches": records,
        "cross": crossover,
    }


def run(times, inputs):
    centers = [certify_event(*e) for e in ORIGINS]
    return {"centers": centers, "old": [switch(16, *e)[1]["n"] for e in EVENTS[16]]}

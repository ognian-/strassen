"""The contact that replaces two coalescing upper edges."""

from fractions import Fraction as Q

from ..fiftyeight import movement_pascal as old
from ..fiftyfive._proofbox import certify, improve, num
from ..fiftyfour._parametric import Dual, active, alpha, other, project, root, test
from ..fiftyseven.rightsets import read


def chart(m, n, w):
    E = active(m, n, w, "E")
    Z, P, R, S, _H, K, _ = E["U"]
    x, t, c = E["A"]
    t = x * (5 + 2 * root(m * 0 + 6))
    v = ((3 * (1 - x * t) / (x + t)) ** 2 - 1) / 2
    L = project(v, 0)
    return (test(t, c, S), test(x, t, R), v), (x, t, c), (Z, P, R, S, L, K)


def check(X):
    (_, slack, v), A, U = chart(*X)
    margins = old.guards(X, A, A, U)
    Z, _P, R, S, L, _K = U
    _r, s = alpha(R), alpha(S)
    cut = num(Q(323, 1000))
    tests = [
        cut - A[1],
        s - cut,
        v - X[0],
        X[0] + X[2] - v,
        test(alpha(L), s, Z),
        test(other(cut, L), other(cut, S), Z),
        test(other(cut, R), other(cut, S), Z),
    ]
    margins["right"] = min(t.report(14)[0] for t in tests)
    assert min(margins.values()) > 0, margins
    return {
        "margins": margins,
        "slack": slack.report(20),
        "contact": [t.report(20) for t in (*A, v)],
    }


def fixed(Y):
    m, n, w, t = Y
    f, U = old.system([m, n, w], "T", (0, 1))
    u = chart(Dual(m), Dual(n, 1), Dual(t, 0, 1))[0][0]
    return [*f, u.a], [[a, b, num(0)] for _, a, b in U] + [[u.n, num(0), u.w]]


def section(m):
    def equations(X):
        return fixed([num(m), *X])

    n, w = old.proposal(m, "T")
    p = improve([n, w, w], equations, 5)
    y, c = certify(p, equations, Q("1e-27"))
    n, w, t = y
    b = check([num(m), n, t])
    assert b["slack"][0] > 0 and (w - t).l > 0
    return [str(m), c, [u.report(20) for u in y], (w - t).report(20), b]


def event(X):
    m, n, w = X
    f, U = old.system(X, "T", (0, 1))
    a, b, c = U[0]
    d, e, f = U[1]
    det = b * f - e * c
    dn = (c * d - a * f) / det
    dw = (a * e - d * b) / det
    v = chart(Dual(m, 1), Dual(n, 0, 1), Dual(w))[0][0]
    q = chart(Dual(m), Dual(n), Dual(w, 1))[0][0]
    dt = -(v.n + v.w * dn) / q.n
    r = chart(Dual(m, 1), Dual(n, dn), Dual(w, dt))[0][1].n
    assert (dw - dt).l > 0 and r.l > 0
    return [v.report(16) for v in (dn, dw, dt, dw - dt, q.n, r)]


def run(times, inputs):
    z = read("movement_pascal", 58)
    assert z["cover"][1]["interval"][-1] == "123/4"
    assert read("movement_pascal", 57)["control"] == read("jumplens")["vertices"]
    out = []
    for j, item in enumerate(z["events"]):
        kind = "H" if j < 2 else "T"
        y, c = certify(
            [Q(a + b, 2 * 10**23) for a, b in item["coordinates"]],
            lambda X, j=j, kind=kind: old.system(X, kind, (0, 1, j + 2)),
            Q("1e-21"),
        )
        out.append(c)
    return {
        "roots": out,
        "at": check(y),
        "slopes": event(y),
        "sections": [section(Q(s)) for s in ("30.73", "30.75")],
    }

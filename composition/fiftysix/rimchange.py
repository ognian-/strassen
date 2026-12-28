"""One-sided three-contact certificates and a strict finite six-wheel improvement."""

from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfive import radiuscap
from ..fiftyfive._proofbox import certify, improve, num
from ..fiftyfour import wheelhull
from ..fiftyfour._support import (
    MINIMUM,
    PAIRS,
    REF,
    SCALE,
    R,
    Z,
    box,
    components,
    dot,
    hessian,
    inverse_approx,
    mm,
    moments,
    mv,
    obj,
    order,
    template,
    variables,
    wheel,
)
from ..fiftythree._bounds import D, I, band

SEED = list(
    map(
        Q,
        (
            ".022486481106",
            ".02242310325",
            ".056997560737",
            ".131518041449",
            ".162807547021",
            ".758917145139",
            ".10503870381",
            ".102534114791",
            ".101131254581",
            "2.975557951034",
            "-2.882332202992",
            ".63480786044",
            ".543664651486",
        ),
    )
)


SEEDS = {
    Q(".51"): SEED,
    Q("0.49"): list(
        map(
            Q,
            [
                "0.024630348648",
                "0.024547614479",
                "0.056882825781",
                "0.131507246142",
                "0.162859830273",
                "0.757712970029",
                "0.105034396012",
                "0.102529730868",
                "0.101127013894",
                "2.975769205851",
                "-2.873395079092",
                "0.632136676879",
                "0.537919112194",
            ],
        )
    ),
    Q("0.53"): list(
        map(
            Q,
            [
                "0.020407419358",
                "0.020359741296",
                "0.057107339456",
                "0.131527717625",
                "0.162756286553",
                "0.760071122615",
                "0.105042502328",
                "0.102537980461",
                "0.101134993944",
                "2.975371685385",
                "-2.890985216032",
                "0.637350883075",
                "0.549131131495",
            ],
        )
    ),
}


def face(p):
    # L0=0 leaves the two edges 12 and 23 with their three spoke sums.
    u, v, w = p
    d = (u * v / (1 - u * v)).sqrt()
    e = (v * w / (1 - v * w)).sqrt()
    s = u * 0
    a, b, c = d * (1 - u), (d + e) * (1 - v), e * (1 - w)
    t = a + b + c
    low = d * (1 - u) * (1 - v) / (u + v - 2 * u * v)
    high = e * (1 - v) * (1 - w) / (v + w - 2 * v * w)
    return (low + a * (b + c) / t, high + b * c / t, s)


def joint(X, target, fixed=None):
    a, b = variables(X[:2])
    A = components((a, b, a, b), 0)
    B = components(variables([X[5], *X[2:5]]), 1)
    C = face(variables(X[6:9]))
    j, k, r, s = X[9:]
    x, y, z = [obj(q, j, k) for q in (A, B, C)]
    F = [*x.b, *y.b[1:], *z.b, x.a - y.a, z.a - x.a]
    rows = []
    for i in range(2):
        rows.append([*x.c[i], *[Z] * 7, A[1].b[i], A[2].b[i], Z, Z])
    for i in range(1, 4):
        rows.append([Z, Z, *y.c[i][1:], y.c[i][0], Z, Z, Z, B[1].b[i], B[2].b[i], Z, Z])
    for i in range(3):
        rows.append([*[Z] * 6, *z.c[i], C[1].b[i], C[2].b[i], Z, Z])
    rows.append(
        [
            *x.b,
            *[-v for v in y.b[1:]],
            -y.b[0],
            Z,
            Z,
            Z,
            A[1].a - B[1].a,
            A[2].a - B[2].a,
            Z,
            Z,
        ]
    )
    rows.append(
        [-x.b[0], -x.b[1], Z, Z, Z, Z, *z.b, C[1].a - A[1].a, C[2].a - A[2].a, Z, Z]
    )
    if fixed is not None:
        F[-1] = X[5] - fixed
        rows[-1] = [num(int(i == 5)) for i in range(13)]
    for aa, bb, u in zip(A, B, moments(target), strict=True):
        F.append(aa.a * r + bb.a * s - u.a)
        rows.append(
            [
                *(v * r for v in aa.b),
                *(v * s for v in bb.b[1:]),
                bb.b[0] * s,
                Z,
                Z,
                Z,
                Z,
                Z,
                aa.a,
                bb.a,
            ]
        )
    return F, rows


def assign(B, u, v):
    seq = [u, 2 - u, v, 4 - v]
    return [
        B[PAIRS.index(tuple(sorted((seq.index(i), seq.index(j)))))] for i, j in PAIRS
    ]


def solve(M, Y):
    r = [a + [v] for a, v in zip(M, Y, strict=True)]
    for i in range(len(r)):
        h = max(range(i, len(r)), key=lambda j: r[j][i].absmax())
        r[i], r[h] = r[h], r[i]
        r[i] = [x / r[i][i] for x in r[i]]
        for j in range(len(r)):
            if j != i:
                r[j] = [x - r[j][i] * y for x, y in zip(r[j], r[i], strict=True)]
    return [row[-1] for row in r]


def labelled(X, T):
    a, b, c, d, e, t = X[:6]
    r, s = X[-2:]
    A = wheel((a, b, a, b))
    B = wheel((t, c, d, e))
    rows = [assign(B, u, v) for u, v in product((0, 2), (1, 3))]
    ids = [0, 2, 3, 5]
    beta = solve(
        [[row[i] for row in rows] for i in ids], [T[i].a - r * A[i] for i in ids]
    )
    assert (sum(beta) - s).l <= 0 <= (sum(beta) - s).h
    assert min(v.l for v in (*beta, r, s)) > 0
    return rows, 1 / (r + s), [v / (r + s) for v in [r, *beta]]


def enter(X, target):
    # Direction transverse to the old five columns.
    A = (X[0], X[1], X[0], X[1])
    rows, old, _ = labelled(X, target)
    extra = assign(wheel((num(Q("1e-12")), *X[6:9])), 0, 1)
    v = [x.a for x in target]
    normal = obj(moments(wheel(A)), *X[9:11])
    margin = obj(moments(extra), *X[9:11]) - normal
    assert margin.l > 0
    for index, step in product(range(2), [Q("1e-7"), Q("-1e-7")]):
        p = list(A)
        p[index] += step
        columns = [wheel(p), *rows, extra]
        masses = solve(list(map(list, zip(*columns, strict=True))), v)
        price = 1 / sum(masses)
        if all(x.l > 0 for x in masses) and (price - old).l > 0:
            return [
                index,
                str(step),
                margin.report(),
                price.report(),
                [m.report() for m in masses],
                (price - old).report(),
            ]
    raise AssertionError("no transverse improvement")


def derivative(Y, J):
    # First variation at the missing low in s=sqrt(u0).
    u, v, w = Y
    d = (u * v / (1 - u * v)).sqrt()
    e = (v * w / (1 - v * w)).sqrt()
    a, b, c = d * (1 - u), (d + e) * (1 - v), e * (1 - w)
    j, k = J
    cost = (a * (b + c) + j * b * c) / (a + b + c)
    l, r = u.sqrt(), w.sqrt()
    s = l + r
    da = l * (1 - u)
    dc = r * (1 - w)
    grad = (
        s * (b + c + k * a) + da * (b + c) + dc * (a + j * b) - (s + da + dc) * cost
    ) / (a + b + c)
    return grad + k * (1 - u) / l + (1 - w) / r


def check(X, T):
    a, b, c, d, e, t, u, v, w, j, k, *_ = X
    assert t.inside(0, 1) and all(
        z.inside(0, 1) and (t - z).l > 0 for z in [a, b, c, d, e, u, v, w]
    )
    A = obj(components(variables((a, b, a, b)), 0), j, k)
    B = obj(components(variables((t, c, d, e)), 1), j, k)
    C = obj(face(variables((u, v, w))), j, k)
    pivots = [hessian(A.c), hessian(B.c, 1), hessian(C.c)]
    assert all(pivots)
    grad = derivative([u, v, w], [j, k])
    assert grad.h < 0 and B.b[0].l > 0
    _, lam, masses = labelled(X, T)
    return {
        "pivots": pivots,
        "derivatives": [z.report() for z in (B.b[0], grad)],
        "support": A.a.report(),
        "gap": (C.a - A.a).report(),
        "R": (t / (1 - t)).report(),
        "variables": [v.report() for v in X],
        "scale": lam.report(),
        "masses": [v.report() for v in masses],
    }


def event(seed, r):
    T = template(r)

    def G(x):
        return joint(x, T)

    p = improve(seed, G, 3)
    X, k = certify(p, G, Q("1e-26"))
    data = check(X, T)
    J = G(X)[1]
    direct = [v.b[0] for v in moments(T)]
    dt = solve(J, [Z] * 10 + direct)[5]
    dg = 1 / solve(J, [Z] * 9 + [num(1), Z, Z, Z])[5]
    # New branch with raw weight z on W. At z=0 its only new
    # derivative is the W column in the three moment equations.
    forward = solve(J, [Z] * 10 + [-v for v in face(X[6:9])])[5]
    a, b = X[:2]
    base = obj(components((a, b, a, b), 0), *X[9:11])
    scale = 1 / (X[-1] + X[-2])
    coefficient = scale * scale * dg / (2 * forward * base)
    assert dt.l > 0 and dg.h < 0 and forward.h < 0 and coefficient.l > 0
    data.update(
        {
            "contraction": k,
            "dt": dt.report(),
            "dg": dg.report(),
            "dt_dbirth": forward.report(),
            "quadratic": coefficient.report(),
            "template": str(r),
        }
    )

    def fixed(x):
        return joint(x, T, Q("0.75"))

    q = improve(p, fixed, 5)
    Y, k1 = certify(q, fixed, Q("1e-26"))
    f = check(Y, T)
    f.update({"contraction": k1, "improvement": enter(Y, T)})
    return [data, f]


def cover():
    code = Path(wheelhull.__file__).with_suffix(".cpp")
    start = (
        (code.parents[1] / "fiftythree" / "wheel.cpp")
        .read_text()
        .partition("struct Proof {")[0]
    )
    suffix = code.read_text()
    guard = "a.h < D)"
    assert suffix.count(guard) == 1
    # Positive gradients are certifying only when room remains below every tested cap.
    suffix = suffix.replace(guard, f"a.h < D-D/{LIMIT})")
    with TemporaryDirectory() as d:
        src = Path(d) / "cap.cpp"
        exe = Path(d) / "cap"
        src.write_text(start + suffix)
        check_output(["g++", "-O3", "-std=c++20", str(src), "-o", str(exe)])
        request = "".join(" ".join(map(str, order(i))) + "\n" for i in range(2))
        rows = iter(check_output([str(exe)], input=request, text=True).splitlines())
    out = []
    for mode in range(2):
        tag, unit, low, peak = map(int, next(rows).split())
        assert (tag, unit, low) == (mode, SCALE, order(mode)[5]) and peak < low
        hist = []
        for line in rows:
            if line == "-1":
                break
            hist.append(list(map(int, line.split())))
        assert sum(Q(n, 1 << d) for d, k, n in hist) == 1
        out.append([peak, sum(t[-1] for t in hist), wheelhull.derivative(mode)])
    assert not list(rows)
    return out


LIMIT = 131072


def tube():
    radii = [Q(v, 10**6) for v in (60, 50, 24, 17, 17, 90, 360, 60, 90)]
    z = Q(1, 10000)
    t = band(1 - Q(1, LIMIT), 1)
    T = template(band(R - z, R + z))
    p = list(map(I.from_number, REF))
    f, B = radiuscap.equations(p, I.from_number(1))
    C = inverse_approx(B)
    X = [band(a - b, a + b) for a, b in zip(REF, radii, strict=True)]
    A = radiuscap.equations(X, t)[1]
    W = mm(C, A)
    c, d, e, j, k, _r, s = p[2:]
    Y = components(variables((t, c, d, e)), 1)
    F = obj(Y, j, k)
    tt = mv(C, [Z, Z, *F.c[0][1:], -F.b[0], *(s * v.b[0] for v in Y)])
    rr = mv(C, [Z] * 6 + [v.b[0] for v in moments(T)])
    dist = []
    for i, (row, v, u, w) in enumerate(zip(W, mv(C, f), tt, rr, strict=True)):
        err = (
            v.absmax()
            + Q(1, LIMIT) * u.absmax()
            + z * w.absmax()
            + sum((t - int(i == k)).absmax() * radii[k] for k, t in enumerate(row))
        )
        dist.append(int(err * 10**12 // (D * radii[i])))
    assert max(dist) < 10**12
    _, lam, masses = labelled(X[:5] + [t] + X[5:], T)
    a, b = variables(X[:2])
    j, k = X[5:7]
    Y = obj(components((a, b, a, b), 0), j, k)
    i, l = map(I.from_number, REF[:2])
    h = obj(components((i, l, i, l), 0), j, k) + dot(Y.b, (a.a - i, b.a - l))
    assert (h - MINIMUM).l > 0
    for v, z in ((j, 2), (k, 4)):
        assert v.l * SCALE > order(0)[z - 1] * D and v.h * SCALE < order(0)[z] * D
    for mode, P in [(0, (a.a, b.a, a.a, b.a)), (1, (t, *X[2:5]))]:
        for v, (lo, hi) in zip(P, box(mode), strict=True):
            assert v.l * SCALE > lo * D and v.h * SCALE <= hi * D
    return {
        "minimum_cap": LIMIT - 1,
        "contractions": dist,
        "scale": lam.report(9),
        "support": h.report(9),
        "masses": [z.report(9) for z in masses],
    }


def run(times, inputs):
    return {
        "cover": cover(),
        "tube": tube(),
        "contacts": [event(SEEDS[r], r) for r in (Q(".51"), Q(".49"), Q(".53"))],
    }

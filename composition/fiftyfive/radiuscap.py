"""Attainment of a sharp support bound on the wheel ray at finite radius."""

from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfour import wheelhull
from ..fiftyfour._support import (
    MINIMUM,
    PAIRS,
    REF,
    SCALE,
    J,
    K,
    R,
    Z,
    box,
    components,
    moments,
    obj,
    order,
    template,
    variables,
    wheel,
)
from ..fiftythree._bounds import D, I, band
from ._proofbox import certify, improve

DEN = 2**24


def equations(p, t):
    a, b = variables(p[:2])
    c, d, e = variables(p[2:5])
    A = components((a, b, a, b), 0)
    B = components((c * 0 + t, c, d, e), 1)
    j, k, r, s = p[5:]
    x, y = obj(A, j, k), obj(B, j, k)
    values = [*x.b, *y.b, x.a - y.a]
    rows = []
    for i in range(2):
        rows.append([*x.c[i], Z, Z, Z, A[1].b[i], A[2].b[i], Z, Z])
    for i in range(3):
        rows.append([Z, Z, *y.c[i], B[1].b[i], B[2].b[i], Z, Z])
    rows.append([*x.b, *[-v for v in y.b], A[1].a - B[1].a, A[2].a - B[2].a, Z, Z])
    for u, v, w in zip(A, B, moments(template(R)), strict=True):
        values.append(u.a * r + v.a * s - w.a)
        rows.append([*(l * r for l in u.b), *(l * s for l in v.b), Z, Z, u.a, v.a])
    return values, rows


def split(X, t, precision):
    a, b, c, d, e, j, k, r, s = X
    A = wheel((a, b, a, b))
    B = wheel((t, c, d, e))
    rows = []
    V = [v.a for v in template(R)]
    # For B use low,low,high,high with arbitrary assignments within each pair.
    for i in (0, 2, 3, 5):
        h, l = PAIRS[i]
        row = []
        for u, v in product((0, 2), (1, 3)):
            seq = [u, 2 - u, v, 4 - v]
            row.append(B[PAIRS.index(tuple(sorted((seq.index(h), seq.index(l)))))])
        rows.append(row)
    rhs = [V[i] - r * A[i] for i in (0, 2, 3, 5)]
    # Interval Gaussian elimination on the true four labelled equations.
    M = [a + [v] for a, v in zip(rows, rhs, strict=True)]
    for i in range(4):
        h = max(range(i, 4), key=lambda j: M[j][i].absmax())
        M[i], M[h] = M[h], M[i]
        M[i] = [x / M[i][i] for x in M[i]]
        for m, row in enumerate(M):
            if m != i:
                M[m] = [x - row[i] * y for x, y in zip(row, M[i], strict=True)]
    weights = [r] + [row[-1] for row in M]
    assert (sum(weights) - r - s).l <= 0 <= (sum(weights) - r - s).h and all(
        v.l > 0 for v in weights
    )
    assert (r * (A[1] - B[0])).l > 0
    h = obj(moments(A), j, k)
    assert (h - MINIMUM).l > 0 and j.inside(*J) and k.inside(*K)
    for mode, P in [(0, (a, b, a, b)), (1, (t, c, d, e))]:
        for v, (lo, hi) in zip(P, box(mode), strict=True):
            assert v.l * SCALE > lo * D and v.h * SCALE <= hi * D
    for v, z in [(j, 2), (k, 4)]:
        assert v.l * SCALE > order(0)[z - 1] * D and v.h * SCALE < order(0)[z] * D
    lam = 1 / (r + s)
    rate = (
        lam
        * s
        * obj(components(variables((t, c, d, e)), 1), j, k).b[0]
        / obj(moments(V), j, k)
    )
    assert rate.l > 0
    return {
        "scale": lam.report(precision),
        "rate": rate.report(precision),
        "support": h.report(precision),
        "masses": [(v * lam).report(precision) for v in weights],
        "variables": [v.report(precision) for v in X],
    }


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
    suffix = suffix.replace(guard, f"a.h < D-D/{DEN})")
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


def tube():
    t = band(1 - Q(1, DEN), 1)
    X, k = certify(REF, lambda p: equations(p, t), Q("2e-6"))
    return [k, split(X, t, 9)]


def point(d):
    t = I.from_number(1 - Q(1, d) if d else 1)

    def f(p):
        return equations(p, t)

    w = improve(REF, f, 4)
    X, k = certify(w, f, Q("1e-45"))
    return [d, k, split(X, t, 40)]


def run(times, inputs):
    return {
        "denominator": DEN,
        "cover": cover(),
        "tube": tube(),
        "points": [point(d) for d in [DEN, 2 * DEN, 0]],
        "controls": wheelhull.controls(),
    }

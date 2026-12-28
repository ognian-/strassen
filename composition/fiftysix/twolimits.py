"""Adjacent equal suprema and the two explicit normalized witness limits."""

from decimal import Decimal as D
from decimal import localcontext

from .compasspairs import HIGH, LOW


def base(z):
    c = z + 1 / z
    h = (c * c + c + 2).sqrt()
    alpha = (h + (h * h - 4).sqrt()) / 2
    delta = (2 * c + 1) * (z - 1 / z) / (2 * h * (alpha - 1 / alpha))
    return alpha, (c + 1) / h, delta


def alternating():
    z = D("0.88")
    for _ in range(8):
        a, _b, d = base(z)
        z = z * (-(a * z**7).ln() / (7 + d)).exp()
    assert abs(z**7 * base(z)[0] - 1) < D("1e-110")
    return z


def normalized(z, m, w):
    # Work with normalized determinant one matrices divided by alpha per date.
    alpha = base(z)[0]
    x, y, v, r = D(1), D(0), D(0), D(1)
    for t in w:
        for i in range(m):
            a, b, c, d = (
                (1 + 1 / z, 1, z, z)
                if ((t == "2") ^ (i % 2 == 1))
                else (1 / z, 1 / z, 1, 1 + z)
            )
            x, y, v, r = (
                (x * a + y * c) / alpha,
                (x * b + y * d) / alpha,
                (v * a + r * c) / alpha,
                (v * b + r * d) / alpha,
            )
    return x + r


def logtop(z, m, w):
    f = normalized(z, m, w)
    a = base(z)[0]
    return ((f + (f * f - 4 * a ** (-24 * m)).sqrt()) / 2).ln() + 12 * m * a.ln()


def root(z, m, w):
    p = z.ln()
    for _ in range(7):

        def step(p, m=m, w=w):
            return 7 * p + logtop(p.exp(), m, w) / (12 * m)

        h = D("1e-45")
        v = step(p)
        if abs(v) < D("1e-102"):
            return p
        p = p - 2 * h * v / (step(p + h) - step(p - h))
    raise AssertionError("precision")


def profile(plane):
    z = D(1) if plane else alternating()
    a, b, d = base(z)
    beta = (1 - b**-2) ** 2
    fee = 2 * D("1.5").ln() if plane else (7 + d) * D(2).ln()
    shift = D(1) if plane else (2 * d * b.ln() / (7 + d)).exp()
    limit = a * a * beta * shift / (3 * fee)

    def fmt(x):
        return f"{x:.14f}"

    rows = []
    for m in (1, 3, 7, 13, 25, 39):
        if plane:
            gap = (logtop(z, m, HIGH) - logtop(z, m, LOW)) / (12 * m * fee)
        else:
            gap = (root(z, m, LOW) - root(z, m, HIGH)) / D(2).ln()
        w = 4 * m + 2
        val = w * a**w * gap
        rows.append([m, fmt(val), fmt(val / limit), fmt(normalized(z, m, LOW) / b**6)])
    return {
        "factor": fmt(a),
        "z": fmt(z),
        "scale_correction": fmt(shift),
        "even": fmt(limit),
        "odd": fmt(limit / a),
        "table": rows,
    }


def run(times, inputs):
    with localcontext() as ctx:
        ctx.prec = 125
        return {"plane": profile(True), "binary": profile(False)}

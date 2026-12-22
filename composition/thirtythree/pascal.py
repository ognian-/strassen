"""Frame transport, projected areas and integer interpolation."""

from math import sqrt, asinh, lgamma, exp, fsum
from fractions import Fraction
from itertools import combinations
from ..thirtytwo.pascal import backup


def integral(f, a, b, n=1024):
    h = (b - a) / n
    return (
        h
        / 3
        * fsum(
            (1 if j in (0, n) else 4 if j % 2 else 2) * f(a + j * h)
            for j in range(n + 1)
        )
    )


def swap(a, b, u):
    # Frame of the canonical boost. Positive boundary is first a then b.
    x, y, X, Y = map(sqrt, (a, b, a + u, b + u))

    def side(x, y, Y):
        return integral(lambda t: x / (1 + sqrt(1 + x * x + t * t)), y, Y)

    def turn(x, y, X, Y):
        return -side(y, x, X) + side(X, y, Y) + side(Y, x, X) - side(x, y, Y)

    omega = turn(x, y, X, Y)
    area = integral(
        lambda t: asinh(Y / sqrt(1 + t * t)) - asinh(y / sqrt(1 + t * t)), x, X
    )
    assert abs(area - omega) + abs(omega + turn(X, y, x, Y)) < 1e-12
    # radial projection to the unit circle, shoelace via line integral
    projected = integral(
        lambda t: (X / (X * X + t * t) - x / (x * x + t * t)), y, Y
    ) + integral(lambda t: (Y / (Y * Y + t * t) - y / (y * y + t * t)), x, X)
    assert abs(projected) < 1e-12
    p = exp(lgamma(a + 1) - lgamma(a) + lgamma(a + b) - lgamma(a + b + 1))
    assert abs(p - a / (a + b)) < 1e-12
    # fixed mass tangent (1,-1) is orthogonal to the ambient radius in square-root coordinates
    dx, dy = 0.5 / x, -0.5 / y
    assert abs(dx * x + dy * y) < 1e-14
    return [
        a,
        b,
        u,
        omega,
        area,
        projected,
        u * u,
        (X - x) * (Y - y),
        p,
        dx * dx + dy * dy,
    ]


def design(k):
    q = backup(k)["coefficients"]
    triples = list(combinations(range(k), 3))

    def loss(values):
        n, d = 0, 1
        for i, j, left in triples:
            a, b, c = values[i], values[j], values[left]
            det = abs((a - c) * (q[j] - q[left]) - (b - c) * (q[i] - q[left]))
            assert det
            for y, z in ((i, j), (i, left), (j, left)):
                t = abs(values[y] - values[z]) + abs(q[y] - q[z])
                if t * d > n * det:
                    n, d, w = t, det, (i, j, left, y, z)
        return Fraction(n, d), w

    base = loss([v * v for v in q])[0]
    assert str(base) == backup(k)["error"][0]
    # Centre a convex broken line. Repeated geometric slope increments,
    # including the truncated final one, never produce a collinear triple.
    options = []
    m = k // 2
    for factor in range(100, 181, 4):
        for start in range(1, 32):
            a = [0, start]
            while len(a) <= m:
                i = len(a)
                a.append(
                    2 * a[-1] - a[-2] + round(2 * start * (factor / 100) ** (i - 1))
                )
            if a[-1] > 8 * m * m:
                break
            values = [a[abs(i - m)] - 4 * m * m for i in range(k)]
            err, w = loss(values)
            options.append((err, w, values))
    e, w, values = min(options)
    assert e < base
    return dict(
        k=k,
        quadratic=str(base),
        trials=len(options),
        best=str(e),
        attained=w,
        backup=values,
        noiseFactor=float(e),
    )


def run(times, inputs):
    panel = [
        swap(a, b, u)
        for u in (0.25, 1, 2)
        for a, b in (
            (0.5, 0.5),
            (1.5, 1.5),
            (4.5, 4.5),
            (0.5, 8.5),
            (2.5, 2.5),
            (8.5, 0.5),
            (0.5, 5.5),
        )
    ]
    designs = [design(k) for k in (29, 41)]
    replay = []
    for d in designs:
        k = d["k"]
        _, _, _, y, z = d["attained"]
        (i,) = set(d["attained"][:3]) - {y, z}
        q = [2 * j - k + 1 for j in range(k)]
        r = d["backup"]
        det = (q[i] - q[z]) * (r[y] - r[z]) - (q[y] - q[z]) * (r[i] - r[z])
        for a, b, u in [(0.5, 5.5, 1), (3.5, 2.5, 0.5), (1.5, 1.5, 2)]:
            true = swap(a, b, u)[3]
            eps = d["noiseFactor"] / 100
            bounds = [swap(a + s * eps, b + s * eps, u)[3] for s in (1, -1)]
            for h, j in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                x = (h * (r[y] - r[z]) - j * (q[y] - q[z])) / (100 * det)
                t = (j * (q[i] - q[z]) - h * (r[i] - r[z])) / (100 * det)
                area = swap(a + x, b + t, u)[3]
                assert max(abs(x), abs(t), abs(x + t)) <= eps + 1e-14
                assert bounds[0] - 1e-13 <= area <= bounds[1] + 1e-13
                replay.append([k, a, b, u, h, j, x, t, true, area, bounds])
    assert swap(0.5, 5.5, 1)[3] > swap(2.5, 2.5, 1)[3]
    return dict(swaps=panel, designs=designs, replay=replay)

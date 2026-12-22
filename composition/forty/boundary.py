"""Compare the attained affine ratio with every edge of the parameter square."""

from .clocks import instances
from .common import get
from fractions import Fraction as F


def run(times, inputs):
    result = []
    for trial, cert, segment in zip(
        instances(), get("clocks", inputs), get("clocks"), strict=True
    ):
        i, j, k, (forms, lines) = trial
        assert [i, j, k] == cert[:3] == segment[:3]
        best = F(cert[5])

        def score(t, x, y):
            vals = sorted(abs(a * t + b * x + c * y) for a, b, c in forms)
            return F(vals[-5], vals[-1])

        u, v = map(F, cert[-2:])
        assert score(1, u, v) == best
        edges = []
        for axis in (0, 1):
            for h in (0, 1):
                V = {F(0), F(1)}
                for a, b, c in lines:
                    if axis:
                        b, c = c, b
                    if b:
                        q = F(-a - c * h, b)
                        if 0 < q < 1:
                            V.add(q)
                z, t = min(
                    (
                        score(
                            q.denominator,
                            *([q.numerator, h * q.denominator][:: (-1 if axis else 1)]),
                        ),
                        q,
                    )
                    for q in V
                )
                assert z >= best
                edges.append([len(V), str(z), str(t)])
        assert F(edges[0][1]) == F(segment[6])
        result.append([i, j, k, all(F(z) > best for n, z, t in edges), edges])
    return result

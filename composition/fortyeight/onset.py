"""One-sided exact order statistics at the first optimum of each clock."""

from fractions import Fraction as Q

from ..forty.clocks import instances
from ..fortyfive.common import get


def run(times, inputs):
    panel = get("clocks", inputs)
    out = []
    rows = iter(panel)
    from ..fortytwo.common import get as control

    for job, ref in zip(instances(), control("clocks"), strict=True):
        if not sum(map(Q, ref[-1][0][:2])):
            continue
        i, j, k, (forms, _lines) = job
        a, b, c, t, flag, (_, w) = next(rows)
        assert [i, j, k] == [a, b, c] and t == w[0]
        T = Q(t)
        _, _, u, v, d, *_ = w

        def active(p, q, *, T=T, d=d, flag=flag, forms=forms):
            L = []
            for h, (x, y, z) in enumerate(forms):
                if not flag:
                    y, z = z, y
                base = x * T.denominator + z * T.numerator
                delta = (x * d + y * p + z * q) * T.denominator - d * base
                sign = 1 if (base, delta) >= (0, 0) else -1
                L.append((base * sign, delta * sign, h, sign))
            L.sort()
            return L[-5], L[-1]

        A, B = active(u, v)
        C, D = active(0, u + v)
        assert A[0] * D[0] == B[0] * C[0]
        lin = A[0] * D[1] + A[1] * D[0] - B[0] * C[1] - B[1] * C[0]
        quad = A[1] * D[1] - B[1] * C[1]

        def sign(x):
            return (x > 0) - (x < 0)

        out.append([i, j, k, [x[2:] for x in (A, B, C, D)], sign(lin), sign(quad)])
    assert next(rows, None) is None
    return out

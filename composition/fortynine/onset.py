"""Right derivative under a unit reallocation at fixed spend."""

from fractions import Fraction as Q

from ..forty.clocks import instances
from ..fortytwo.common import get as control
from .common import old


def run(times, inputs):
    tests = iter(old("clocks"))
    out = []
    for job, ref in zip(instances(), control("clocks"), strict=True):
        if not sum(map(Q, ref[-1][0][:2])):
            continue
        i, j, k, (forms, _) = job
        a, b, c, t, flag, (_, w) = next(tests)
        assert [a, b, c] == [i, j, k]
        T = Q(t)

        def local(speed, turn):
            rows = []
            for h, (x, y, z) in enumerate(forms):
                if not flag:
                    y, z = z, y
                base = x * T.denominator + z * T.numerator
                delta = speed * z + turn * (y - z)
                s = 1 if (base, delta) >= (0, 0) else -1
                rows.append((s * base, s * delta, h))
            rows.sort()
            return rows[-5], rows[-1]

        def score(speed, turn):
            A, B = local(speed, turn)
            C, D = local(speed, 0)
            return [
                A[1] * D[0] + A[0] * D[1] - B[1] * C[0] - B[0] * C[1],
                [u[2] for u in (A, B, C, D)],
            ]

        assert score(1, 0)[0] == 0
        # Compare with the approach from the certified witness.
        u, v, d = w[2:5]
        assert (
            score((u + v) * T.denominator - d * T.numerator, u * T.denominator)[0] < 0
        )
        out.append([i, j, k, score(0, 1), score(1, 1), score(1, 0)])
    return out

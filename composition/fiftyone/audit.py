"""Class arithmetic and clocks. No estimate of unknown density constants."""

from collections import Counter
from fractions import Fraction as Q

from ..campaign51_pilot import path
from ..rival_pilot import horizon, visits


def run(times, inputs):
    # Uniform margin for the explicit argument.
    s = sum(Q(2, (2 * k + 1) * 7 ** (2 * k + 1)) for k in range(5))
    assert 3 / s < Q(1042818, 100000) < Q(1046, 100)
    D = 3750000000
    assert 3749381030 + 13122 + 13 < D and D + 2**27 < 2**32 and 8 * D < 7 * 2**32
    checks = []
    for e in range(1, 9):
        m = 3 ** (e + 1)
        for i in range(3**e):
            x = 6 * i + 3
            assert (3 * x + 1) // 2 == 9 * i + 5
            for k in (0, 1, 7):
                y = x + 2 * m * k
                assert (y // 6) % 3**e == i and (
                    3 * y + 1
                ) // 2 == 9 * i + 5 + 3 * m * k
        for sign in (-1, 1):
            t = e + 2
            q = 3**t
            h = horizon(t)
            v = visits(t, sign, [h])[h]
            counts = Counter()
            for i, a in enumerate(v):
                x = 6 * i + 3
                if x > q or 2 * x <= q:
                    continue
                seen = 0
                for d, (z, j) in enumerate(path(x, h, sign)):
                    if d + j > h:
                        break
                    if z in (1, 5):
                        bit = 1 if z == 1 else 2
                        if not seen & bit:
                            counts[i % 3**e, z] += 1
                        seen |= bit
                assert seen == a
            checks.append(
                [
                    e,
                    sign,
                    [
                        [
                            z,
                            sum(counts[i, z] for i in range(3**e)),
                            sum(counts[i, z] > 0 for i in range(3**e)),
                        ]
                        for z in (1, 5)
                    ],
                ]
            )
    return {"bound": str(3 / s), "counts": checks}

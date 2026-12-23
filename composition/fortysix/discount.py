"""One-parameter maximum certified perturbation of a translated cap system."""

from fractions import Fraction as F
from itertools import combinations

from ..fortyfive.pilots.verify import box, corners


def run(times, inputs):
    # The worst B and D coordinates and C sum occur at the first square.
    n = 100000
    Q = [(16 + n, 0), (16, n), (16 + n, n), (16, 0)]
    caps = [
        (1, 0, F(".99991")),
        (0, 1, F(".999")),
        (1, 1, F("1.41")),
        (1, F(".30"), F("1.006")),
    ]
    margins = [
        min(a * x + b * y - c for x, y in corners(box(p)))
        for p, (a, b, c) in zip(Q, caps)
    ]

    def test(k):
        eps = F(3 * k, 10**9)
        if min(margins) <= eps:
            return
        log = []
        for (a, b, c), (r, s, t) in combinations(caps, 2):
            c -= eps
            t -= eps
            u = t * (a * a + b * b) - c * (a * r + b * s)
            v = c * (r * r + s * s) - t * (a * r + b * s)
            slack = (v * c + u * t) ** 2 - (v * a + u * r) ** 2 - (v * b + u * s) ** 2
            if min(u, v, slack) <= 0:
                return
            log.append(list(map(str, (v, u, slack))))
        return log

    k = int(min(margins) * 10**9 / 3)
    while not test(k):
        k -= 1
    assert not test(k + 1)
    return dict(
        margins=list(map(str, margins)),
        cert=test(k),
        nano=k,
        discount=str(F(k, 10**9) ** 2 / 4),
    )

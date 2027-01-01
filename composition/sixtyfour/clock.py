"""Clock separation by positive differences and the signed Hankel test."""

import itertools
from fractions import Fraction as Q
from math import comb

from ..sixtythree.rootlaw import ratio
from ._write import emit


def poly(h):
    if h == 0:
        return [[1], [0, 1], [0, 0, 1], [0, 0, 0, 1]]
    if h == 1:
        return [[1], [3, 2], [6, 9, 3], [10, 25, 18, 4]]
    n = h - 3
    return [
        [1],
        [2 * h + 1, 2],
        [2 * h * h + 5 * h, 4 * h + 6, 3],
        [56, 65, 27, 4]
        if h == 2
        else [
            132 + 115 * n + 48 * comb(n, 2) + 8 * comb(n, 3),
            4 * h * h + 18 * h + 14,
            6 * h + 15,
            4,
        ],
    ]


def val(c, s):
    return sum(a * s**j for j, a in enumerate(c))


def checks(h):
    c = poly(h)
    gaps = [
        x[j] * y[j + 1] - x[j + 1] * y[j]
        for x, y in itertools.pairwise(c)
        for j in range(len(x) - 1)
    ]
    for i in [1, 2, 3]:
        b = poly(h + 1)
        gaps.append(
            32 * (val(c[i - 1], Q(1, 2)) * b[i][0] - val(c[i], Q(1, 2)) * b[i - 1][0])
        )
    for i, j in [(2, 1), (3, 1), (3, 2)]:
        b = poly(h + j)
        # Compare R_i(h) with R_{i-j}(h+j).

        gaps.append(
            8
            * (
                val(c[i - 1], Q(1, 2)) * b[i - j][0]
                - val(c[i], Q(1, 2)) * b[i - j - 1][0]
            )
        )
    assert all(int(x) == x and x > 0 for x in gaps)
    return list(map(int, gaps))


def det(H):
    a = [list(r) for r in H]
    d = 1
    for i in range(len(a)):
        j = next((k for k in range(i, len(a)) if a[k][i]), None)
        if j is None:
            return 0
        if j != i:
            a[i], a[j] = a[j], a[i]
            d = -d
        u = a[i][i]
        d *= u
        for j in range(i + 1, len(a)):
            z = a[j][i] / u
            a[j] = [x - z * y for x, y in zip(a[j], a[i], strict=True)]
    return d


def run():
    for h in range(9):
        for s in map(Q, range(1, 5)):
            assert ratio(h, s, 4) == [s * val(c, s) for c in poly(h)]
    a = [checks(h) for h in range(3, 9)]
    certificate = []
    while a:
        certificate.append(a[0])
        a = [
            [y - x for x, y in zip(u, v, strict=True)] for u, v in itertools.pairwise(a)
        ]
    assert min(min(v) for v in certificate) >= 0
    values = []
    for h in range(6):
        m = h + 1 + (h + 1) // 2
        w = [Q(0)] * h + ratio(h, Q(1, 4), 4 * m + 4)
        for stride in (1, 2):
            x = w[::stride]
            u = det([x[i : i + m] for i in range(m)])
            assert u and not det([x[i : i + m + 1] for i in range(m + 1)])
            values.append([h, stride, m, str(u)])
    return {"small": [checks(1), checks(2)], "forward": certificate, "hankel": values}


if __name__ == "__main__":
    emit(run)

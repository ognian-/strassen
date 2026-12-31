"""Small exact checks for the Green assessment. Run with Python 3.10+."""

from fractions import Fraction as F
from itertools import pairwise, product

states = range(1, 6)
cells = list(product(states, repeat=2))


def thresholds():
    count = 0
    for a, k, (left, right) in product(
        range(1, 8),
        range(1, 7),
        [(F(1), F(1)), (F(1, 2),) * 2, (F(1, 2), 1), (F(1, 3), F(2, 3))],
    ):
        # Integrate monomials of the physical threshold up to the smaller radius.
        def moment(i, j, end, k=k, a=a, left=left, right=right):
            return (
                F(k, k + a * (i + j))
                * end ** (k + a * (i + j))
                / left ** (a * i)
                / right ** (a * j)
            )

        p = (
            moment(0, 0, left)
            - moment(1, 0, left)
            - moment(0, 1, left)
            + moment(1, 1, left)
        )
        singles = left**k - moment(1, 0, left) + right**k - moment(0, 1, right)
        d = singles - 2 * p
        q, c, C = F(a, k), left**k, right**k
        assert p == q * c / (q + 1) * (1 - (left / right) ** a / (2 * q + 1))
        assert d == q * (C + c) / (q + 1) - 2 * p
        assert (q * d == p) == (left == right)
        if left == right:
            assert k * p == a * d and (p + d) * (2 * p + d) / (2 * p) == c
        if a == k:
            assert d - p == (C - c) ** 2 / (2 * F(C))
        count += 1
    return count


def path(i, j, k, power=1):
    a, b = sorted((i, j * k))
    return F(1, power + 1) / b**power * (1 - F(power, power + 2) * a / b)


def paired(sign):
    a, left = [0, 0, 0, -1, 1], [1, -2, 1, 0, 0]

    def read(f):
        return sum(
            F(4 + sign * (a[i - 1] * left[j - 1] + left[i - 1] * a[j - 1]), 100)
            * f(i, j)
            for i, j in cells
        )

    def hits(i, j, k):
        def val(x):
            return min(1, i * x) * min(1, j * k * x)

        cuts = sorted({F(0), F(1, i), F(1, j * k), F(1)})
        return sum(
            (y - x) * (val(x) + 4 * val((x + y) / 2) + val(y)) / 6
            for x, y in pairwise(cuts)
        )

    assert read(lambda i, j: (F(1, i) - F(1, j)) ** 2 * min(i, j) / 2) == F(281, 3000)
    assert read(lambda i, j: min(1, F(i, 5)) * min(1, F(j, 2))) == F(540 - sign, 1000)
    assert read(lambda i, j: hits(i, j, 1)) == F(1993, 3000)
    return read(lambda i, j: hits(i, j, 2))


def contrast(f):
    return [f(i, j) - f(i, 5) - f(5, j) + f(5, 5) for i, j in cells if max(i, j) < 5]


def elimination(rows):
    # Return independent input row numbers and the inverse error bound if square.
    m = len(rows)
    pivots, labels = {}, []
    for index, row in enumerate(rows):
        v = row + [F(i == index) for i in range(m)]
        for col, w in pivots.items():
            v = [x - v[col] * y for x, y in zip(v, w)]
        col = next((i for i in range(16) if v[i]), None)
        if col is None:
            continue
        v = [x / v[col] for x in v]
        pivots = {j: [x - w[col] * y for x, y in zip(w, v)] for j, w in pivots.items()}
        pivots[col] = v
        labels.append(index)
    if len(labels) != 16:
        return labels, None
    cols = list(zip(*(pivots[j][16:] for j in range(16))))
    outputs = [contrast(lambda a, b, cell=cell: F((a, b) == cell)) for cell in cells]
    norm = max(
        sum(abs(sum(x * y for x, y in zip(v, col))) for col in cols) for v in outputs
    )
    return labels, norm


def slopes():
    ks = sorted({F(i, j) for i, j in cells})
    first = [contrast(lambda i, j, k=k: path(i, j, k)) for k in ks]
    second = [contrast(lambda i, j, k=k: path(i, j, k, 2)) for k in ks]
    mix = [[(x + y) / 2 for x, y in zip(u, v)] for u, v in zip(first, second)]
    kernel = [-1, 1, 0, 0, 1, 1, 0, -2, 0, 0, 0, 0, 0, -2, 0, 2]

    def dot(row):
        return sum(x * y for x, y in zip(row, kernel))

    assert all(dot(row) == 0 for row in first)
    assert dot(second[ks.index(1)]) == F(-1, 24)
    assert len(elimination(first)[0]) == 15
    assert len(elimination(first[:15] + [second[ks.index(1)]])[0]) == 16
    labels, norm = elimination(mix)
    assert len(labels) == 16
    assert labels == list(range(16))
    assert 85677461 < norm < 85677462
    print("mixed slopes", [str(ks[i]) for i in labels], "error multiplier", float(norm))
    grid = [
        contrast(lambda i, j, a=a, b=b: max(0, 1 - F(i, a)) * max(0, 1 - F(j, b)))
        for a, b in product(range(2, 6), repeat=2)
    ]
    assert elimination(grid)[1] == 256


def flux():
    count = 0
    for A, R, (x, y, z), (c, s) in product(
        (40, 70, 120),
        (F(1, 3), F(1), F(2)),
        ((0, 0, 0), (1, 0, 0), (1, 2, 1), (-1, 1, 3)),
        ((1, 0), (F(3, 5), F(4, 5))),
    ):
        B, P, r = A - 1 - x * x - y * y - z * z, x * x + y * y, R**2
        readings = []
        for u, v in ((c, s), (-s, c), (-c, -s), (s, -c)):
            a, b = x + R * u, y + R * v
            depth = 1 - (1 + a * a + b * b + z * z) / A
            assert depth > 0
            readings.append(6 * depth**2 * (a * u + b * v))
        assert A * A * sum(readings) / (24 * R) - r * r == (B - 2 * P) * (B - 2 * r)
        # The other two triangle projections are -u/2 plus or minus sqrt(3)*v/2.
        u, v = F(x * c + y * s), F(-x * s + y * c)
        t, d2, L = -u / 2, 3 * v * v / 4, (B - r) / A
        pair = (
            2 * ((L - 2 * R * t / A) ** 2 + 4 * r * d2 / A**2) * (R + t)
            - 8 * R * (L - 2 * R * t / A) * d2 / A
        )
        triangle = (readings[0] + 6 * pair) / 3
        assert triangle - sum(readings) / 4 == 6 * r * (u**3 - 3 * u * v * v) / A**2
        count += 1
    return count


if __name__ == "__main__":
    assert paired(1) - paired(-1) == F(-23, 540000)
    print(
        thresholds(),
        "threshold cases,",
        flux(),
        "flux cases, five-state controls passed",
    )
    slopes()

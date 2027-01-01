"""Exact angular thresholds for the finite beta polynomials."""

import itertools
from fractions import Fraction as Q
from math import comb, lcm

from ._write import emit


def mass(h, d=3):
    return Q(1, d * comb(h + d, h))


def cert(coeff):
    # For p(t) with 0<=t<=1, Bernstein controls of the same degree.
    m = len(coeff) - 1
    v = [c / comb(m, i) for i, c in enumerate(coeff)]
    b = [sum(comb(j, i) * v[i] for i in range(j + 1)) for j in range(m + 1)]
    scale = lcm(*(x.denominator for x in b))
    b = tuple(int(x * scale) for x in b)

    def divide(a, depth):
        if min(a) >= 0 and max(a) > 0:
            return [""]
        assert depth < 24 and a[0] >= 0 and a[-1] >= 0
        left, right = [], []
        for i in range(m + 1):
            left.append(a[0] << (m - i))
            right.append(a[-1] << (m - i))
            a = [v + w for v, w in itertools.pairwise(a)]
        return ["0" + x for x in divide(left, depth + 1)] + [
            "1" + x for x in divide(right[::-1], depth + 1)
        ]

    return divide(b, 0)


def continuous(d, skew=False):
    def a(h):
        return mass(h, d) * (1 if skew else h)

    def second(i):
        return a(i) - 2 * a(i + 1) + a(i + 2)

    assert all(second(i) >= 0 for i in range(1, 63))
    # Tail proof. Pair F_j and F_{j+1} and drop unused nonnegative terms.
    bound = sum((2 * j + 1) * min(second(j), second(j + 1)) for j in range(2, 58, 2))
    assert bound > 120 * a(60)
    assert 2 * second(2) > a(60) / 4
    u0, u1 = [0], [1]
    c = []
    negative = {}
    cases = {}
    for h in range(1, 60):
        # U_(h-1)(2t-1) is the same kernel for both channels.
        c.append(Q(0))
        c = [x + a(h) * y for x, y in zip(c, u1, strict=True)]
        assert sum(c) > 0
        if c[0] < 0:
            negative[h] = str(c[0])
        else:
            assert c[0] > 0 or h == 2
            cases[h] = cert(c)
        u0, u1 = (
            u1,
            [
                (4 * u1[j - 1] if j else 0)
                - (2 * u1[j] if j < h else 0)
                - (u0[j] if j < h - 1 else 0)
                for j in range(h + 1)
            ],
        )
    return {
        "negative": negative,
        "leaves": cases,
        "tail": [str(bound), str(120 * a(60)), str(2 * second(2)), str(a(60) / 4)],
    }


def nu(x):
    if not x:
        return None

    def p(i):
        return (i & -i).bit_length() - 1

    return p(x.numerator) - p(x.denominator)


def expected(n):
    k = n.bit_length() - 1
    if n in [12, 13]:
        return n - 8
    if n in (1 << k, (1 << k) + 1):
        return 0
    return 2 if n in (3 << (k - 1), (3 << (k - 1)) + 1) and k >= 4 else 1


def arithmetic():
    # Check exceptional intervals and the first nine complete binary bands.
    S = Q(0)
    hist = {}
    for n in range(4, 2048):
        h = n - 3
        S += h * h * mass(h)
        loss = nu(S) + n.bit_length() - 1
        assert loss == expected(n)
        hist[loss] = 1 + hist.get(loss, 0)
    return hist


def run():
    return {
        "real": {d: continuous(d) for d in (3, 4, 5, 6)},
        "imaginary": continuous(2, True),
        "binary": arithmetic(),
    }


if __name__ == "__main__":
    emit(run)

"""Parametric integral certificates for all maximal three-copy Walsh pairs."""

from itertools import product
from math import gcd

from ..eto_pilot import extract, kernel, walsh
from .slack import classify


def maps(left, right):
    out = []
    for group in (left, right):
        # Complement the input words to undo the Walsh reindexing.
        for weighted in [False, True]:
            out.append(
                [
                    [
                        int(i == k) * (p if weighted else int(p != 0))
                        for k, p in group[::-1]
                    ]
                    for i in range(1 + max(x for x, w in group))
                ]
            )
    return out


def verify(left, right, scale):
    h = [[walsh(i, j) for j in range(8)] for i in range(8)]
    raw = extract(h, left, right, scale)
    a, b, c, d = maps(left, right)
    for i, j, k, last in product(
        range(len(a)), range(len(b)), range(len(c)), range(len(d))
    ):
        assert sum(
            a[i][x] * b[j][x] * c[k][y] * d[last][y] * h[x ^ 7][y ^ 7]
            for x, y in product(range(8), repeat=2)
        ) == scale * int(i == j and k == last)
    return dict(**raw, maps=[a, b, c, d])


def expression(t):
    # Multiplying the two lists by t(t+1) and t(1-t) removes all denominators.
    last = t * (1 + t)
    r = t * (1 - t)
    a = [-(1 + t), (t * t - 1) * (1 + t), 0, t * last, last, -t * t, -t, last]
    b = [-t * r, -(1 + t) * r, -(1 + t) * (1 - t), r, 1 - t, t, -t * t, -r]
    return a, b, last * r


def five():
    left = [0, 0, 0, 0, 0, 1, 1, 2]
    right = [0, 0, 1, 2, 1, 3, 3, 4]
    # Degree at most six. Seven distinct evaluations prove the polynomial
    # identities before any specialization or division.
    data = []
    for t in range(-3, 4):
        a, b, v = expression(t)
        x = extract(
            [[walsh(i, j) for j in range(8)] for i in range(8)],
            list(zip(left, a)),
            list(zip(right, b)),
            v,
        )
        data.append(x["multiplier"])
    a, b, v = expression(-2)
    u, w = gcd(*a), gcd(*b)
    z = verify(
        list(zip(left, [x // u for x in a])),
        list(zip(right, [-x // w for x in b])),
        -v // (u * w),
    )
    z["scale_samples"] = data
    return z


def seven():
    return verify(
        [(int(i != 0), 1 if not i else -1) for i in range(8)],
        [(0, 0)] + [(j - 1, 1) for j in range(1, 8)],
        1,
    )


def curve():
    # A non-Walsh control requiring the determinant branch. The first
    # five rank-one evaluations lie on a conic. The last two are unused.
    X = [[1, t, 0] for t in range(-2, 3)] + [[0, 0, 1], [0, 0, 0], [0, 0, 0]]
    vectors = [[a * a, a * b, b * b, c * c] for a, b, c in X]
    d = list(kernel(list(zip(*vectors)), 8))
    f = [0, 1, 0, 1, 0, 2, 0, 0]
    F = [f] + [[a + b for a, b in zip(w, f)] for w in d]
    assert classify(F) == "conic"
    for r in F:
        for i, j in product(range(3), repeat=2):
            assert sum(v * x[i] * x[j] for v, x in zip(r, X)) == 2 * int(i == j)
    return dict(coefficients=F, outputs=X, multiplier=2)


def run(times, inputs):
    z = seven()
    one = verify([(0, int(i == 0)) for i in range(8)], [(j, 1) for j in range(8)], 1)
    return dict(eight=one, seven=z, five=five(), curve=curve())

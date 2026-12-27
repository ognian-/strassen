"""A bounded-density obstruction using the first five moments of radial distance."""

from fractions import Fraction as Q
from math import comb

from ..fiftyfour.jetspan import upper
from ..fiftyfour.jetvolume import determinant, matrix


def cums(real):
    moments = [Q(3**t, 2 * t + 1) if real else Q(1) for t in range(6)]
    k = [0]
    for j in range(1, 6):
        k.append(
            moments[j]
            - sum(
                comb(2 * j - 1, 2 * i - 1) * k[i] * moments[j - i] for i in range(1, j)
            )
        )
    return k


def moments(B, columns):
    # Solve once for the rational inverse.
    M = [
        [Q(v) for v in x] + [Q(int(i == j)) for j in range(6)] for i, x in enumerate(B)
    ]
    for j in range(6):
        r = M[j] = [z / M[j][j] for z in M[j]]
        for i in range(6):
            if i != j:
                M[i] = [x - M[i][j] * y for x, y in zip(M[i], r, strict=True)]
    A = [x[6:] for x in M]

    def width(z):
        return sum(x * y * A[i][j] for i, x in enumerate(z) for j, y in enumerate(z))

    lambdas = [3 * width(z) for z in columns] + [A[i][i] for i in range(6)]
    assert sum(lambdas) == 6 and min(lambdas) > 0 and max(lambdas) <= 1
    sigma = [cums(False)] * len(columns) + [cums(True)] * 6
    L = [
        sum(k[j] * v**j for k, v in zip(sigma, lambdas, strict=True)) for j in range(6)
    ]
    a, b, c, d = L[2:]
    assert a < 0 and b > 0 and c < 0 and d > 0
    lo = 9 * a * a + 96 * sum(
        k[2] ** 2 * v**4 for k, v in zip(sigma, lambdas, strict=True)
    )
    hi = 105 * a * a
    return [
        1,
        6,
        48 + a,
        480 + 30 * a + b,
        5760 + 720 * a + 48 * b + c + lo / 3,
        80640 + 16800 * a + 1680 * b + 70 * c + d + 70 * hi / 3,
    ]


def ratio(n, D, test, B):
    expectation = sum(x * y for x, y in zip(test, B, strict=True))
    assert expectation > 0
    positive = sum(Q(3 * t * 5 ** (3 + i), 3 + i) for i, t in enumerate(test))
    assert positive > 0
    return ((Q(22, 7) ** 3 * positive / (6 * expectation * 12**3)) ** 2) * Q(
        D, 4 ** (n - 1)
    )


def prove(n):
    P = upper()[1][4]
    G = matrix(n, P)
    rows = []
    for J in P:
        I = (-1, 0, *J)
        D = determinant([[G[i, j] for j in I] for i in I])
        rows.append((D, J))
    rows.sort(reverse=True)
    (D, orders), (second, _) = rows[:2]
    uniform = (Q(22, 7) ** 3 * 8**3 / (6 * 12**3)) ** 2
    assert uniform * second < 4 ** (n - 1)
    I = (-1, 0, *orders)
    gram = [[G[i, j] for j in I] for i in I]
    columns = [[(1 - i % 2), i % 2, *[comb(i, j) for j in orders]] for i in range(1, n)]
    M = moments(gram, columns)
    test = [200000, -100000, 18500, -1600, 65, -1]
    result = ratio(n, D, test, M)
    return {
        "width": n,
        "orders": orders,
        "other": len(rows) - 1,
        "last_other": int(1000000 * uniform * second / 4 ** (n - 1)),
        "leading": int(result * 1000000),
        "moments": [int(x * 10**8) for x in M],
    }


def run(times, inputs):
    z = prove(624)
    assert z["leading"] < 1000000
    return z

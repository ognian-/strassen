"""A signed projective overlap and two clocks behind the same hit probability."""

from fractions import Fraction as Q
from itertools import product
from math import comb

from sympy import I, Matrix, Rational, eye, simplify

PROB = [Q(13, 16), Q(1, 16)]


def charts():
    coords = []
    for sign in (-1, 1):
        x, y = sign * (1 + I), 2 - I
        A = Matrix([x, y])
        B = Matrix([1 / x, y / x]).applyfunc(simplify)
        C = Matrix([1 / y, x / y]).applyfunc(simplify)
        q, r = B
        assert (Matrix([q / r, 1 / r]) - C).applyfunc(simplify) == Matrix.zeros(2, 1)
        AB = Matrix([[-1 / x**2, 0], [-y / x**2, 1 / x]])
        AC = Matrix([[0, -1 / y**2], [1 / y, -x / y**2]])
        BC = Matrix([[1 / r, -q / r**2], [0, -1 / r**2]])
        assert (BC * AB - AC).applyfunc(simplify) == Matrix.zeros(2)

        def metric(Z):
            d = (1 + (Z.H * Z)[0]).simplify()
            return (d * eye(2) - Z * Z.H) / d**2

        assert (AB.H * metric(B) * AB - metric(A)).applyfunc(simplify) == Matrix.zeros(
            2
        )
        assert simplify(AB[1, 1] * x) == 1
        assert simplify(B.dot(B.conjugate())) == 3
        coords.append(
            [[str(t) for t in V] for V in [A, B, C, AB[:, 1].applyfunc(simplify)]]
        )
    return coords


def gamma_moment(k):
    # T squared is uniform when X and E are iid rate-one exponentials.
    a = Q(1, 4)
    if not k:
        return Q(1)
    return a + (a - a ** (2 * k)) / (2 * k - 1)


def miss(n, shared):
    if not shared:
        return (1 - sum(PROB) / 2) ** n
    return sum((1 - p) ** n for p in PROB) / 2


def best(n, b, shared):
    # b blind dates, then the correct chart for every remaining date.
    scores = []
    for w in product((0, 1), repeat=b):
        counts = [n - b + w.count(i) for i in (0, 1)]
        scores.append((1 - sum(miss(t, shared) for t in counts) / 2, w))
    a, w = max(scores)
    assert a == 1 - (miss(n - b // 2, shared) + miss(n - (b + 1) // 2, shared)) / 2
    return [n, b, a, w]


def equal_spectrum():
    states = list(product(range(2), repeat=2))
    matrices = [
        Matrix(4, 4, lambda i, j, k=k: Rational(int(states[i][k] == states[j][k]), 2))
        for k in (0, 1)
    ]
    for P in matrices:
        assert P * P == P == P.T and P.rank() == 2
    q = Matrix([Rational(PROB[a].numerator, PROB[a].denominator) for a, _ in states])
    return [str((q.T * P * q)[0] / 4) for P in matrices]


def mixed():
    a = Matrix([1, -1, 0, 0, 0])
    b = Matrix([0, 0, 1, -2, 1])
    D = a * b.T + b * a.T
    P = [Matrix.ones(5) / 5 + s * D / 20 for s in (1, -1)]
    assert P[0].charpoly().all_coeffs() == P[1].charpoly().all_coeffs()
    assert all(min(M) > 0 and M * Matrix.ones(5, 1) == Matrix.ones(5, 1) for M in P)

    def vector(x):
        return Matrix([min(1, x * j) for j in (5, 4, 3, 2, 1)])

    def measure(x, y):
        return [(vector(x).T * M * vector(y))[0] / 5 for M in P]

    for j in range(1, 51):
        q = vector(Rational(j, 50))
        assert not (a.dot(q) * b.dot(q))
        for n in range(1, 7):
            assert q.dot(P[0] ** n * q) == q.dot(P[1] ** n * q)
    return [str(x) for x in measure(Rational(1, 5), Rational(1, 2))]


def family(k):
    low = Q(1, 2 ** (4 * k))

    # One third of common radii are small enough to saturate.
    def survives(j):
        return Q(2, 3) * (1 - low) ** j > Q(1, 2)

    lo, hi = 0, 2 ** (4 * k)
    while hi - lo > 1:
        j = (lo + hi) // 2
        if survives(j):
            lo = j
        else:
            hi = j
    assert survives(hi - 1) and not survives(hi)
    return [k, hi]


def run(times, inputs):
    actual = [gamma_moment(k) for k in range(5)]
    finite = [sum(p**k for p in PROB) / 2 for k in range(5)]
    assert actual[:3] == finite[:3] and actual[3] != finite[3]
    gamma = [
        sum(comb(j, k) * (-1) ** k * actual[k] for k in range(j + 1)) for j in range(5)
    ]
    assert gamma[:3] == [miss(i, True) for i in range(3)]
    data = [
        [best(n, b, s) for n in range(1, 5) for b in range(n + 1)]
        for s in (False, True)
    ]
    return {
        "charts": charts(),
        "moments": [actual, finite],
        "two_hits": equal_spectrum(),
        "success": data,
        "gap": [family(i) for i in range(1, 4)],
        "two_radii": mixed(),
    }

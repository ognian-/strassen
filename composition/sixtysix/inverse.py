"""Independent arithmetic checks of projection, ruling swaps and the two fields."""

from collections import Counter
from fractions import Fraction
from itertools import pairwise, product


def residual(a, b, c, t, s):
    return 21 * (s - 2 * a * b - Fraction(c * c, 4)) - (t - a - b - Fraction(c, 2)) ** 2


def panel():
    # Coordinates are checked by polarizing the full five-dimensional lattice:
    # P1, P2, h1h2, Delta_T and a perpendicular vector of square two.
    for a, b, n, j, v in product(range(-2, 3), repeat=5):
        c = 4 * n
        t = a + b + 2 * n + 21 * j
        s = 2 * a * b + 4 * n * n + 21 * j * j + 2 * v * v
        assert residual(b, a, c, t, s) == 42 * v * v
    assert residual(1, 1, 2, 24, 24) == residual(0, 0, 4, 2, 4) == 0
    for u, v, r, s in product(range(-3, 4), repeat=4):
        assert (u + v) * (r + s) - 2 * (u * s + v * r) == (u - v) * (r - s)
    out = []
    for k in (4, 5, 6):
        N = 24 + 8 * k * k
        for sign in ([1] * N, [(-1) ** (i % 3) for i in range(N)]):

            def obstruction(d, sign=sign, N=N):
                return [sign[i] * d[i] - sign[0] * d[0] for i in range(1, N)]

            assert not any(obstruction(sign))
            for i in range(N):
                unit = [0] * N
                unit[i] = 1
                col = obstruction(unit)
                assert any(col)
                if i:
                    assert col[i - 1] == sign[i] and sum(map(abs, col)) == 1
        assert -8 * k * k + N == 24
        out.append({"k": k, "N": N, "rank": N - 1, "global_term": -8 * k * k})

    # Order three on the two-dimensional quotient with Gram [[2,-1],[-1,2]]
    def dot(u, v):
        x, y = u
        a, b = v
        return 2 * x * a + 2 * y * b - x * b - y * a

    def act(u):
        x, y = u
        return -y, x - y

    e = (1, 0), (0, 1)
    assert all(dot(x, y) == dot(act(x), act(y)) for x, y in product(e, repeat=2))
    assert all(act(act(act(x))) == x for x in e)
    tr = sum(act(x)[i] for i, x in enumerate(e))
    return {"panels": out, "trace": tr, "variance": [0, 4 - tr * tr, 0]}


def trans(a):
    return [list(z) for z in zip(*a, strict=True)]


def mat(a, b):
    return [
        [sum(x * y for x, y in zip(u, v, strict=True)) for v in trans(b)] for u in a
    ]


def field(p, d):
    # Gaussian periods in a real cyclic extension. Product in the period basis.
    H = {j for j in range(1, p) if pow(j, (p - 1) // d, p) == 1}
    B = []
    while len(B) < d:
        first = min(set(range(1, p)) - set().union(*B))
        B.append(sorted(i * first % p for i in H))

    def mul(i, j):
        c = Counter((x + y) % p for x in B[i] for y in B[j])
        assert all(len({c[t] for t in s}) == 1 for s in B)
        return [c[s[0]] - c[0] for s in B]

    T = [[-sum(mul(i, j)) for i in range(d)] for j in range(d)]
    A = [mul(0, i) for i in range(d)]
    assert mat(A, T) == mat(T, trans(A))

    def legendre(i, j):
        return 0 if i == j else 1 if pow((j - i) % d, (d - 1) // 2, d) == 1 else -1

    P = [
        [
            (
                int(i == j) + 2 * legendre(i, j)
                if d == 7
                else 2 * int(i == j) + legendre(i, j) - 1
            )
            for j in range(d)
        ]
        for i in range(d)
    ]
    assert mat(P, trans(P)) == T
    # Characteristic polynomial, monic first, by Newton identities.
    I = [[int(i == j) for j in range(d)] for i in range(d)]
    M = I
    trace = [d]
    coeff = [1]
    for k in range(1, d + 1):
        M = mat(M, A)
        trace.append(sum(M[i][i] for i in range(d)))
        value = -sum(coeff[j] * trace[k - j] for j in range(k))
        assert not value % k
        coeff.append(value // k)

    def val(t):
        return sum(c * t ** (d - j) for j, c in enumerate(coeff))

    cuts = [Fraction(i, 16) for i in range(-64, 65)]
    intervals = [[str(l), str(r)] for l, r in pairwise(cuts) if val(l) * val(r) < 0]
    assert len(intervals) == d
    return {
        "p": p,
        "degree": d,
        "orbits": B,
        "gram": T,
        "root": P,
        "operator": A,
        "poly": coeff,
        "brackets": intervals,
        "trace": trace,
        "rank": 38 - (21 // d - 2),
        "variance": 21 * (21 // d) * trace[2] - (21 // d * trace[1]) ** 2,
    }


def run():
    return {"controls": panel(), "fields": [field(29, 7), field(7, 3)]}


if __name__ == "__main__":
    from ._write import emit

    emit(run)

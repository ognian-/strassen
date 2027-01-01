"""An unequal quintic with an eight-output Hessian, and delays d in degree d-1."""

from itertools import product
from math import comb

from sympy import Matrix, eye, zeros
from sympy import Rational as Q

from .calibrations import save
from .ruler import derivative, encode, kernel, mix, prod


def det(u, v):
    return mix(
        (
            (1, prod(derivative(u, 0), derivative(v, 1))),
            (-1, prod(derivative(u, 1), derivative(v, 0))),
        )
    )


def socle():
    f = {(0, 0): 1, (1, 1): -1}
    g = {(0, 0, 0): 1, (1, 1, 1): -2}
    h = prod(f, g)
    j = det(f, g)
    a, b = derivative(h, 0), derivative(h, 1)
    H = det(a, b)

    def vector(v):
        return Matrix([v.get((0,) * i + (1,) * (6 - i), 0) for i in range(7)])

    U = Matrix.hstack(
        *[
            vector(prod(x, y))
            for x in (a, b)
            for y in ({(0, 0): 1}, {(0, 1): 1}, {(1, 1): 1})
        ],
        vector(H),
    )
    row = U.inv()[-1, :]
    # Hodge pairing of a cubic per pair, before the fourth-power combination.
    scalars = [
        (row * vector(prod(j, {(0,) * i + (1,) * (3 - i): 1})))[0] for i in range(4)
    ]
    JJ = (row * vector(prod(j, j)))[0]
    assert (4**8) * JJ**4 / 6 == 216
    return scalars, JJ


def moments():
    c, _ = socle()
    M = {}
    for u in product(range(4), repeat=4):
        key = ()
        t = Q(4**8, 6)
        for i, k in enumerate(u):
            key += (2 * i,) * k + (2 * i + 1,) * (3 - k)
            t *= c[k]
        M[key] = t
    assert M[(1,) * 3 + (3,) * 3 + (5,) * 3 + (7,) * 3] == Q(1, 486)
    return M


def evaluate(P, A):
    return sum(c * A.get(a, 0) for a, c in P.items())


def quintic():
    M = moments()
    k = [len(kernel(M, i)) for i in range(4)]
    assert k == [0, 0, 4, 36]
    g = {(0, 2): 1, (4, 6): 1}
    checks = zeros(8)
    for i in range(8):
        N = tuple(
            sorted(
                [i] + [j for j in (1, 3, 5, 7) if i // 2 != j // 2 for _ in range(2)]
            )
        )
        for j in range(8):
            checks[i, j] = 6 * evaluate(prod(g, g, {N: 1}, {(j,): 1}), M)
    expected = eye(8) * 2
    for i in range(8):
        expected[i, i ^ 1] = 1
    assert checks == Q(16, 81) * expected
    # A matrix and vector of coefficients. Keep b fixed and break a single equation.
    B = Matrix([1, 1, 1, 1])
    A = Matrix.hstack(
        *(eye(8)[:, i] for i in range(3)),
        -sum((eye(8)[:, i] for i in range(3)), zeros(8, 1)),
    )
    assert A.rank() == 3 and A * B == zeros(8, 1)
    bad = A.copy()
    bad[7, 0] += 1
    failed = checks * bad * B
    assert bad.rank() == 4 and failed[6] != 0
    return {
        "quotient": list(map(str, socle()[0])),
        "square": str(socle()[1]),
        "kernels": k,
        "hessian": encode(checks),
        "solution": encode(A),
        "b": encode(B),
        "altered": encode(bad),
        "reading": encode(failed),
    }


def delay(d):
    # Coefficients in x^a (t w)^b. Cross-check a finite partial-derivative example.
    C = {(d, 0): 1, (d - 1, 1): d}
    X = {(1, 0): 1, (0, 1): 1}
    G = {(d - 1, 0): 1}
    for j in range(d - 1):
        G[d - 2 - j, j + 1] = (d - 1) * (-1) ** j
    for (a, b), x in X.items():
        for (u, v), y in G.items():
            C[a + u, b + v] = C.get((a + u, b + v), 0) - x * y
    C = {k: v for k, v in C.items() if v}
    assert C == {(0, d): (-1) ** (d - 1) * (d - 1)}
    # Term surviving mod (x_i,y_i^(d-1)) in w^d N, w=sum y_i, N_i=d-2-u_i.
    N = [0, d - 3, d - 3, d - 2]
    h = {(0, 0, 0, 0): 1}
    for _ in range(d):
        v = {}
        for u, w in h.items():
            for i in range(4):
                if u[i] + N[i] >= d - 2:
                    continue
                key = u[:i] + (u[i] + 1,) + u[i + 1 :]
                v[key] = v.get(key, 0) + w
        h = v
    assert h == {(d - 2, 1, 1, 0): d * (d - 1)}
    normal = sum(comb(4, i) * (-d) ** (3 - i) for i in range(4))
    assert d * normal - 1 == -((d - 1) ** 4)
    return [d, N, C[0, d], (-1) ** d * (d - 1) ** 2 * d // 2]


def run():
    return {
        "quintic": quintic(),
        "delays": [delay(d) for d in (*range(3, 14), 21, 33, 64, 127)],
    }


if __name__ == "__main__":
    save(run())

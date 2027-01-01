"""One filtered split and two identical moment packets with different supports."""

from sympy import (
    Matrix,
    diag,
    diff,
    expand,
    eye,
    hessian,
    symbols,
    zeros,
)
from sympy import Rational as Q

from .calibrations import save

x, y, u, v = symbols("x y u v")
z, w = symbols("z w")
H = x * (x - 2 * y) * (x**2 - y**2)


def vec(h, k):
    p = expand(h)
    return Matrix([p.coeff(x, j).coeff(y, k - j) for j in range(k + 1)])


def binary(f, g):
    h = f * g
    a, b = diff(h, x), diff(h, y)
    j = diff(f, x) * diff(g, y) - diff(f, y) * diff(g, x)
    R = Matrix.hstack(
        *[vec(t * q, 4) for t in (a, b) for q in (x, y)],
        vec(hessian(h, (x, y)).det(), 4),
    )
    return [str((R.inv()[-1, :] * vec(p * j, 4))[0]) for p in (y * y, x * y, x * x, j)]


def divergence():
    cols = []
    row = []
    for t in (x, y):
        for j in range(4):
            q = x**j * y ** (3 - j)
            cols.append(vec(q * diff(H, t), 6))
            row.append(vec(diff(q, t), 2)[1])
    A = Matrix.hstack(*cols)
    L = Matrix([row[:7]]) * A[:, :7].inv()
    assert L * A == Matrix([row])
    bad = []
    for t, goal in (
        (y, -(u + v) * (7 * u - 5 * v) / 9),
        (x, -(u + v) * (13 * u + v) / 9),
    ):
        actual = (L * vec(t**2 * (u * x * x + v * y * y) ** 2, 6))[0]
        assert expand(actual - goal) == 0
        bad.append(str(actual.subs({u: 1, v: 1}) / 8))
    return [str(a) for a in L], bad


def recover():
    # The other two binary pairs act as untouched spectators.
    # A sole degree-eight moment has exponents (0,2,1,1,1,1,1,1).
    deg = [e + 1 for e in (0, 2, 1, 1, 1, 1, 1, 1)]
    G = Matrix([x, z**2 + x * y, w**2, y**3 + 2 * y * z**2])
    F = x * (x**3 - 2 * y**3) + z**4 - w**4
    first = diag(0, 1, -1, 0)
    first[0, 3] = first[3, 0] = -1
    A = first.copy()
    A[0, 0] = x**2 - 3 * y**2
    A[0, 1] = A[1, 0] = y
    assert expand((G.T * A * G)[0] - F) == 0
    N = first.inv() * (A - first)
    assert N**3 == zeros(4) and N**2 != zeros(4)
    B = eye(4) + N / 2 - N**2 / 8
    assert B.det() == 1 and (B.T * first * B).expand() == A
    T = (B * G).expand()
    f = Matrix([T[0], T[1] - T[2]])
    g = Matrix([-2 * T[3], T[1] + T[2]])
    assert expand(f.dot(g) - F) == 0
    return {
        "degrees": deg,
        "change": [[str(t) for t in r] for r in B.tolist()],
        "lift": [list(map(str, f)), list(map(str, g))],
    }


def run():
    a = binary(x + y, x * (x - 2 * y) * (x - y))
    b = binary(x - y, x * (x - 2 * y) * (x + y))
    c = binary(x**2 - y**2, x**2 + y**2)
    d = binary(x, x**3 - 2 * y**3)
    r = [
        str((3 * Q(i) - Q(j)) * Q(c[1]) ** 3 * 3**8 / 6)
        for i, j in zip(a[:3], b[:3], strict=True)
    ]
    assert r == ["0", "1/48", "0"] and Q(c[1]) ** 4 * 3**8 / 3 == Q(1, 48)
    assert Q(d[0]) * Q(c[1]) ** 3 * 3**8 / 6 == -Q(1, 96)
    return {
        "binary": [a, b, c, d],
        "same": r,
        "pole": divergence(),
        "recovery": recover(),
    }


if __name__ == "__main__":
    save(run())

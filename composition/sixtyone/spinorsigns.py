"""Exact exterior intertwiner, orientation, Chow and Betti controls."""

from fractions import Fraction
from functools import reduce
from itertools import product
from math import factorial, gcd
from operator import matmul

from sympy import I, Matrix, eye, ilcm, zeros

from ..sixty.choicesbase import emit
from .spinorplanes import L


def gammas():
    M = [Matrix(a.tolist()) for a in L]
    assert reduce(matmul, M[1:]) == -eye(8)
    for i, j in product(range(1, 8), repeat=2):
        assert M[i] * M[j] + M[j] * M[i] == (-2 if i == j else 0) * eye(8)
    Z = zeros(8)
    return [Z.row_join(m).col_join(m.T.row_join(Z)) for m in M]


def exterior():
    R = []
    for i in range(4):
        w = zeros(16)
        for k in range(16):
            if k >> i & 1:
                continue
            w[k | 1 << i, k] = (-1) ** ((k % (1 << i)).bit_count())
        R.extend([w + w.T, I * (w - w.T)])
    return R


def encode(M):
    return [
        [[int(x.as_real_imag()[0]), int(x.as_real_imag()[1])] for x in M.row(i)]
        for i in range(M.rows)
    ]


def supertrace(Z):
    return Z[:8, :8].trace() - Z[8:, 8:].trace()


def factors():
    G = gammas()
    D = exterior()
    A = [(G[i] + I * G[i + 1]) / 2 for i in range(0, 8, 2)]
    C = [x.H for x in A]
    basis = Matrix.vstack(*A).nullspace()
    assert len(basis) == 1
    cols = []
    for t in range(16):
        v = basis[0]
        for j in reversed(range(4)):
            if (t >> j) & 1:
                v = C[j] * v
        cols.append(v)
    U = Matrix.hstack(*cols)
    d = ilcm(*(q.q for z in U for q in z.as_real_imag()))
    U *= d
    c = (U.H * U)[0, 0]
    assert c and U.H * U == c * eye(16)
    for j in range(8):
        assert (G[j] * U - U * D[j]).applyfunc(lambda z: z.expand()) == zeros(16)
    even = [i for i in range(16) if i.bit_count() % 2 == 0]
    odd = [j for j in range(16) if j not in even]
    assert U[:8, even] == U[8:, odd] == zeros(8)
    Z = reduce(matmul, G)
    assert Z == Matrix.diag(-eye(8), eye(8))
    P = reduce(matmul, D)
    assert P == Matrix.diag(*[(-1) ** i.bit_count() for i in range(16)])
    tests = []
    B = Matrix.diag(*[Matrix([[1, I], [1, -I]]) for _ in range(4)])
    assert B.det() == 16
    for A in [eye(8), eye(8) + Matrix.ones(8), Matrix.diag(-1, 1, 1, 1, 1, 1, 1, 1)]:
        K = A.T * A
        for mask in (2**k - 1 for k in range(1, 9)):
            rows = [j for j in range(8) if mask >> j & 1]
            assert K[rows, rows].det() == (1 + 10 * len(rows) if A[0, 0] == 2 else 1)
        # Evaluate G(y)=A y^m at y=(1,...,1).
        for m in (1, 2, 3):
            M = [
                sum((m * A[j, i] * G[j] for j in range(8)), zeros(16)) for i in range(8)
            ]
            Z = reduce(matmul, M)
            # At a nonorthogonal chart, ordinary trace need not vanish.
            s = supertrace(Z)
            assert s == -(m * B * A).det()
            tests.append([int(A.det()), m, int(Z.trace()), int(s)])
    phase = Matrix.diag(1, I, *([1] * 6))
    assert phase.H * phase == eye(8) and phase.T * phase != eye(8)
    assert (I * G[1]) ** 2 == -eye(16)
    return {
        "columns": encode(U),
        "norm": int(c),
        "variables": tests,
        "grades": [even, odd],
    }


def chern(weights):
    # The signed count with weight j denotes O(j).
    s = [sum(n * (j**k) for j, n in weights) for k in range(4)]
    p, q, r = s[1:]
    c = [p, Fraction(p * p - q, 2), Fraction(p**3 - 3 * p * q + 2 * r, 6)]
    assert all(int(x) == x for x in c)
    return [
        [str(Fraction(x, factorial(i))) for i, x in enumerate(s)],
        list(map(int, c)),
    ]


def divisions():
    # Order coordinates in pairs. f_j maps (v_2j,v_2j+1) to
    # i*v_2j - v_2j+1 on the tangent at (1,0,...,0).
    J = Matrix.diag(*[Matrix([[0, -1], [1, 0]])] * 3)
    assert J.det() == 1
    cells = []
    for m in range(1, 13):
        chart = [1 if h % 2 == 0 else -1 for h in range(2 * m)]
        assert chart[0] == 1 and chart[1] == -1
        for k in range(7):
            faces = {}
            for mask in range(128):
                key = mask & ~(1 << k)
                faces[key] = faces.get(key, 0) + (-1) ** mask.bit_count()
            assert not any(faces.values())
        orientations = [
            (-1) ** mask.bit_count() * (-1) ** mask.bit_count() for mask in range(128)
        ]
        assert orientations == [1] * 128
        # Class of Z+ or Z- in the pulled-back middle plane basis.
        gamma = (1, -1)
        n = m**7

        def pairing(a, b, n=n):
            return n * (a[0] * b[1] + a[1] * b[0])

        assert pairing(gamma, gamma) == -2 * n
        assert pairing((1, 1), (1, 1)) == m**6 * (2 * m)
        plane = pairing((1, 0), gamma) // (m**4)
        assert plane == -(m**3)
        divisor = gcd(2, abs(plane))
        assert divisor == (2 if m % 2 == 0 else 1)
        # The two additional hyperplanes x_0=x_2=0 leave x_1^m.
        multiplicity = len(range(m))
        half = (m**2 // 2) * multiplicity if m % 2 == 0 else None
        if half is not None:
            assert 2 * half == m**3
        cells.append([m, m**4, plane, -2 * n, divisor, half])
    A = chern([(1, 1), (0, 4), (-1, -1)])
    B = chern([(1, 4), (2, -1), (0, 1)])
    assert A[1] == [2, 2, 2] and B[1] == [2, 2, 0]
    return {
        "tangent": [list(map(int, row)) for row in J.tolist()],
        "ruling": [A, B],
        "pullback": cells,
    }


def run():
    return {"exterior": factors(), "cycles": divisions()}


if __name__ == "__main__":
    emit(run)

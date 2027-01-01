"""Blind-to-the-frame reconstruction of a nondiagonal quartic pullback."""

from collections import Counter
from itertools import combinations, combinations_with_replacement
from math import factorial, isqrt
from math import prod as multiply
from random import Random

from sympy import I, Matrix, eye, zeros
from sympy import Rational as Q

from .calibrations import save
from .ruler import derivative, encode, kernel, linear, mix, polar, prod, substitute

LABELS = tuple(range(8))
PAIRS = list(combinations(LABELS, 2))


def generate():
    # Keep the challenge reproducible and independent of the decoder.
    rng = Random(170361)
    R = eye(8)
    for j in (1, 3, 5, 7):
        R[j, j - 1] = rng.choice((-2, -1, 1, 2))
    R[3, 3] = 2
    B = eye(8)
    for i, j in PAIRS:
        B[i, j] = rng.choice((-2, -1, 0, 1, 2))
    B[4, 4] = 3
    B[7, 7] = -1
    return R, B


def packet(R, B):
    l = [linear(r) for r in R.tolist()]
    W = [prod(g, g) for g in l]
    H = [mix(zip(r, W, strict=True)) for r in B.tolist()]
    F = mix((1, prod(v, v)) for v in H)
    dual = prod(*(linear(r) for r in R.inv().T.tolist()))
    moments = {
        a: c
        * multiply(factorial(k) for k in Counter(a).values())
        / (48 * R.det() * B.det())
        for a, c in dual.items()
    }
    return F, moments


def evaluate(P, A):
    return sum(c * A.get(a, 0) for a, c in P.items())


def triangular(W):
    L = eye(8)
    # This chart has a triangular flag, recovered from the leading derivatives.
    for i in reversed(LABELS):
        h = next(v for v in W if (i, i) in v)
        for j in range(i):
            L[i, j] = Q(h.get((j, i), 0), 2 * h[(i, i)])
        a = linear(L.row(i))
        b = prod(a, a)
        W = [mix(((1, z), (-z.get((i, i), 0), b))) for z in W]
        assert all(i not in mon for z in W for mon in z)
    assert not any(W)
    return L


def chart(F, L):
    K = substitute(F, [linear(r) for r in L.inv().tolist()])
    A = zeros(8)
    for (i, j, k, h), x in K.items():
        assert i == j and k == h
        A[i, k] = A[k, i] = x if i == k else x / 2
    return A


def orient(A, r):
    B = zeros(8)
    C = A.copy()
    for i in LABELS:
        x = C[i, i]
        y = Q(isqrt(int(x.p)), isqrt(int(x.q)))
        assert x > 0 and y * y == x
        B[i, :] = C[i, :] / y
        C -= B.row(i).T * B.row(i)
    if B.det() != r:
        B[7, :] = -B.row(7)
    assert B.det() == r and B.T * B == A
    return B


def decode(F, moments):
    assert not kernel(moments, 0) and not kernel(moments, 1)
    W = kernel(moments, 2)
    assert len(W) == 8
    L = triangular(W)
    A = chart(F, L)
    Y = prod(*(linear(r) for r in L.tolist()))
    c = evaluate(Y, moments)
    B = orient(A, 1 / (48 * c * L.det()))
    return L, B, c


def monomial_squares(R):
    X = [linear(r) for r in R.inv().tolist()]
    visible = []
    for i, j in combinations_with_replacement(LABELS, 2):
        a = prod(X[i], X[i], X[j], X[j])
        if any(len(set(m)) == 4 for m in a):
            visible.append([i, j])
    return visible


def readings(A, c):
    # Direct Griffiths reduction in the adapted input coordinates.
    Y = tuple(LABELS)
    Z = [{(i, i): 1} for i in LABELS]
    U = [mix(zip(row, Z, strict=True)) for row in A.tolist()]
    V = [prod({(i,): 4}, u) for i, u in enumerate(U)]
    values = []
    deriv = -6 * c
    for v in [eye(8).col(i) for i in LABELS] + [
        eye(8).col(i) + eye(8).col(j) for i, j in PAIRS
    ]:
        h = mix(zip(v, Z, strict=True))
        w = A.LUsolve(v)
        numer = [prod({Y[:i] + Y[i + 1 :]: w[i] / 4}, h) for i in LABELS]
        assert mix((1, prod(a, b)) for a, b in zip(V, numer, strict=True)) == prod(
            {Y: 1}, h, h
        )
        reduced = mix((1, derivative(a, i)) for i, a in enumerate(numer))
        assert set(reduced) <= {Y}
        # Two mixed terms, pole five to pole four, twelve from second differentiation.
        values.append(2 * 12 * c * reduced.get(Y, 0) / 4)
    Qdual = polar([-2 * u / deriv for u in values])
    assert Qdual * A == eye(8)
    return values, deriv, Qdual


def planes(B):
    y = eye(8)
    rows = Matrix.vstack(*(y.row(i) + I * y.row(i + 1) for i in range(0, 8, 2)))
    alt = rows.copy()
    alt[3, 7] = -I
    top = B.T * B
    c = B.T * rows[0, :].T
    for M in (rows, alt):
        Z = Matrix.hstack(*(M * B).nullspace())
        assert Z.rank() == 4 and (Z.T * top * Z).expand() == zeros(4)
        assert (c.T * Z).expand() == zeros(1, 4)
    assert Matrix.vstack(rows, alt).rank() == 5
    return c


def run():
    assert not monomial_squares(eye(8))
    R, B = generate()
    F, mo = packet(R, B)
    L, H, c = decode(F, mo)
    assert L != R and H != B and packet(L, H) == (F, mo)
    A = H.T * H
    values, deriv, Qdual = readings(A, c)
    candidate = planes(H)
    assert (candidate.T * Qdual * candidate)[0].expand() == 0
    rival = eye(8)
    rival[0, 1] = 1
    other = rival * H
    F2, mo2 = packet(L, other)
    assert F != F2 and mo2 == mo
    Qbad = readings(other.T * other, c)[-1]
    assert (candidate.T * Qbad * candidate)[0].expand() == 1 - 2 * I
    swap = eye(8)
    swap[7, 7] = -1
    F3, mo3 = packet(L, swap * H)
    assert F3 == F and mo3 == {x: -y for x, y in mo.items()}
    assert decode(F3, mo3)[1] == swap * H
    assert H.det() * L.det() * 256 * c == Q(16, 3)
    J = 256 * L.det()
    scalar = -48 * H.det()
    assert c * J * scalar == -256
    return {
        "raw_x": encode(R),
        "raw_y": encode(B),
        "moments": [["".join(map(str, k)), str(v)] for k, v in sorted(mo.items())],
        "F": [["".join(map(str, k)), int(v)] for k, v in sorted(F.items())],
        "recovered_input": encode(L),
        "recovered_output": encode(H),
        "matrix": encode(A),
        "support": encode(Qdual),
        "visible_squares": monomial_squares(L),
        "derivative": str(deriv),
        "hessians": [str(u) for u in values],
        "orientation": str(scalar),
        "socle": str(256 * c * L.det()),
        "rival": encode(Qbad),
    }


if __name__ == "__main__":
    save(run())

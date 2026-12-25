"""Integral moment charts, merging addresses, sparse Hankel recovery and jet tariffs."""

from itertools import combinations
from math import comb, factorial, lcm, log, prod

import numpy as np
import sympy as sp
from sympy.matrices.normalforms import smith_normal_form


def chart(points):
    n = len(points)
    return sp.Matrix(n, n, lambda i, j: points[j] ** int(i))


def smith(A):
    return [abs(int(x)) for x in smith_normal_form(A, domain=sp.ZZ).diagonal()]


def transforms(a, h, n):
    V = chart([a + h * j for j in range(n)])
    B = sp.Matrix(n, n, lambda i, j: comb(int(j), int(i)))
    Q = sp.Matrix(n, n, lambda i, j: (-1) ** int(i + j) * comb(int(j), int(i)))
    assert B * Q == Q * B == sp.eye(n)
    S = sp.zeros(n)
    poly = [1]
    for k in range(n):
        S[k, : k + 1] = sp.Matrix([poly])
        poly = [u - (a + k * h) * v for u, v in zip([0, *poly], [*poly, 0])]
    D = sp.diag(*(factorial(j) * h**j for j in range(n)))
    assert S * V * Q == D
    In = S.inv()
    assert S.det() == 1 and all(v.is_Integer for v in In) and In * D * B == V
    return V, S, Q, D


def folding():
    A, S, Q, D = transforms(3, 2, 4)
    B, T, R, E = transforms(-5, 3, 3)
    kr = sp.kronecker_product
    assert kr(S, T) * kr(A, B) * kr(Q, R) == kr(D, E)
    F = kr(D, E)
    ds = smith(F)
    assert ds == smith(kr(A, B))

    # Symmetric tensors and symmetric quotient, in their own integral bases.
    def sym(X, quotient):
        d = X.rows
        W = sp.kronecker_product(X, X)
        keep = [(i, j) for i in range(d) for j in range(i, d)]
        Y = sp.zeros(d * d, len(keep))
        Z = sp.zeros(len(keep), d * d)
        for k, (i, j) in enumerate(keep):
            Y[i * d + j, k] = Z[k, i * d + j] = 1
            if quotient:
                Z[k, j * d + i] = 1
            else:
                Y[j * d + i, k] = 1
        assert Z * Y == sp.eye(len(keep))
        V = Z * W * Y
        assert V * Z == Z * W if quotient else Y * V == W * Y
        return V

    for q in (True, False):
        assert sym(S, q) * sym(A, q) * sym(Q, q) == sym(D, q)
    # The swap quotient -> sum fold is integral in both normalizations.
    N = pascal(4)
    M = sp.zeros(7, 16)
    for i in range(4):
        for j in range(4):
            M[i + j, i * 4 + j] = 1
    assert pascal(7) * M == M * kr(N, N)
    # Independent addresses retain the label even if their sum is fixed.
    v = sp.zeros(16, 1)
    v[1] = 1
    v[4] = -1
    assert M * v == sp.zeros(7, 1) and M * kr(N, N) * v == sp.zeros(7, 1)
    assert kr(N, N) * v != sp.zeros(16, 1)
    return {
        "tensor": ds,
        "symmetric": smith(sym(D, True)),
        "averaging_obstruction": 2,
        "sum_rank": M.rank(),
    }


def pascal(n):
    return sp.Matrix(n, n, lambda i, j: comb(int(j), int(i)))


def spaced():
    out = []
    for a, h, n in [(0, 1, 7), (-8, 3, 7), (9, -2, 7), (0, 1, 37)]:
        V, S, Q, D = transforms(a, h, n)
        result = {"a": a, "h": h, "n": n, "smith": [abs(int(u)) for u in D.diagonal()]}
        if n < 10:
            assert smith(V) == result["smith"]
            result.update({"falling": S.tolist(), "undo_binomial": Q.tolist()})
        out.append(result)
    return out


def reciprocal():
    g = [3, 5, 7, 9, 11]
    x = [2 + sp.Rational(1, j) for j in g]
    V = chart(x)
    n = len(x)
    S = sp.Matrix(n, n, lambda i, j: comb(int(i), int(j)) * (-2) ** max(0, int(i - j)))
    # Natural lattice of input weights scaled independently by denominators.
    D = sp.diag(*(t ** (n - 1) for t in g))
    A = S * V * D
    assert A == chart(g)[::-1, :]
    # Alternative using separately cleared *output* powers on the original input.
    H = lcm(*g)
    B = sp.diag(*(H**k for k in range(n))) * S * V
    assert all(v.is_Integer for v in B) and V.inv() * V == sp.eye(n)
    return {
        "points": list(map(str, x)),
        "input_scaling": [int(x) for x in D.diagonal()],
        "output_base": H,
        "input_index": smith(A),
        "output_index": smith(B),
    }


def jets(t, m):
    """Hasse evaluation functionals of orders [0,m_i) on ascending monomials."""
    n = sum(m)
    return sp.Matrix(
        [
            [
                comb(k, j) * x ** (k - j) if k >= j else 0
                for x, q in zip(t, m)
                for j in range(q)
            ]
            for k in range(n)
        ]
    )


def recover(seq, K):
    n = 2 * K
    assert len(seq) >= n
    H = sp.Matrix(K, K, lambda i, j: seq[i + j])
    d = H.rank()
    if not d:
        assert all(v == 0 for v in seq)
        return {"support": [], "coefficients": []}
    b = H[:d, :d]
    v = -b.inv() * sp.Matrix(seq[d : 2 * d])
    coeff = [*v, 1]
    assert all(
        sum(a * x for a, x in zip(coeff, seq[j : j + d + 1])) == 0
        for j in range(len(seq) - d)
    )
    X = sp.Symbol("X")
    roots = sorted(sp.roots(sum(c * X**i for i, c in enumerate(coeff))).items())
    assert sum(m for _, m in roots) == d
    Z = jets(*zip(*roots))
    weights = Z.inv() * sp.Matrix(seq[:d])
    assert Z * weights == sp.Matrix(seq[:d])
    return {
        "support": [[str(x), m] for x, m in roots],
        "coefficients": list(map(str, weights)),
        "monic_low_first": list(map(str, coeff)),
        "hankel_det": str(b.det()),
        "jet_det": str(Z.det()),
    }


def samples(t, m, a, K):
    assert len(a) == sum(m) <= K and all(a[sum(m[: i + 1]) - 1] for i in range(len(m)))
    s = []
    for k in range(2 * K + 4):
        words = [
            comb(k, j) * x ** (k - j) if k >= j else 0
            for x, n in zip(t, m)
            for j in range(n)
        ]
        s.append(sum(v * z for v, z in zip(a, words)))
    result = recover(s, K)
    assert result["support"] == [[str(x), b] for x, b in zip(t, m)]
    assert result["coefficients"] == list(map(str, a))
    det = prod((y - x) ** (r * q) for (x, r), (y, q) in combinations(zip(t, m), 2))
    assert det == jets(t, m).det()
    result["observed"] = 2 * K
    return result


def sparse():
    def positive(K):
        n = 2 * K - 1
        v = [
            sum((-1) ** j * comb(n, j) * j**d for j in range(n + 1))
            for d in range(n + 1)
        ]
        assert v[:-1] == [0] * n and v[-1] == -factorial(n)
        return {
            "K": K,
            "positive_weights": [comb(n, j) for j in range(n + 1)],
            "first": v[-1],
        }

    assert recover([0] * 8, 4)["support"] == []
    twin = chart([1, 1, 4])
    assert twin * sp.Matrix([2, 3, -2]) == twin * sp.Matrix([1, 4, -2])
    return {
        "plain": samples([-2, 0, 3], [1, 1, 1], [2, 5, -4], 5),
        "reciprocal": samples(
            sorted(3 + sp.Rational(1, k) for k in (3, 5, 7, 9)),
            [1] * 4,
            [1, -4, 9, -3],
            4,
        ),
        "confluent": samples([-2, 0, 5], [2, 1, 3], [3, 6, 9, 1, -1, 2], 6),
        "collision": samples([1, 4], [1, 1], [5, -2], 3),
        "sharp": [positive(k) for k in range(1, 7)],
    }


def motions(m):
    # Read a scalar coefficient from a moment of moving atoms.
    n = sum(m)
    a = [(i, v) for i, b in enumerate(m) for v in range(b)]
    H = []
    B = []
    price = []
    det = 1
    for k in range(max(m)):
        d = sum(b > k for b in m)
        price.append(d)
        det *= prod(factorial(i) * comb(k + i, k) for i in range(d))
        for j in range(d):
            H.append([comb(k + j, k) * i**j * v**k for i, v in a])
            B.append([comb(i, j) * comb(v, k) for i, v in a])
    det *= prod(factorial(v) for _, v in a)
    H = sp.Matrix(H)
    B = sp.Matrix(B)
    assert abs(H.det()) == det and abs(B.det()) == 1
    for k in range(len(price)):
        z = sum(price[: k + 1])
        assert z == sum(min(b, k + 1) for b in m)
        assert B[:z, :].rank() == H[:z, :].rank() == z
    assert H.inv() * H == B.inv() * B == sp.eye(n)
    return {
        "multiplicities": m,
        "per_order": price,
        "unit_plus_order": sum((k + 1) * v for k, v in enumerate(price)),
        "power_det": det,
        "power": smith(H),
        "two_pascal": smith(B),
    }


def conditioning():
    rows = {}
    for tag, a in [
        ("raw", range(8)),
        ("reciprocal", [2 + 1 / (2 * i + 3) for i in range(8)]),
        ("log", [log(j) for j in range(2, 10)]),
    ]:
        x = np.array(a, dtype=float)
        V = np.vander(x, increasing=True)
        Z = np.vander((x - np.mean(x)) / (0.5 * np.ptp(x)), increasing=True)
        # Controlled precision in the report. Treat as indicative only.
        rows[tag] = [f"{np.linalg.cond(A):.2e}" for A in (V, Z)]
    return rows


def run(times, inputs):
    # Convert small exact SymPy matrix entries to plain integers for the archive.
    result = {
        "gaps": spaced(),
        "products": folding(),
        "reciprocal": reciprocal(),
        "sparse": sparse(),
        "fees": [motions([2, 1]), motions([4, 3, 2, 1]), motions([5, 4, 4, 3, 2, 2])],
        "numerical": conditioning(),
    }
    for x in result["gaps"][:-1]:
        for tag in ("falling", "undo_binomial"):
            x[tag] = [list(map(int, r)) for r in x[tag]]
    return result

"""Integral readback of the translated four-point construction."""

from collections import Counter
from math import gcd, prod

from sympy import Matrix, Symbol, eye

from ..fiftythree.rigidboxes import target
from ._paired import height
from ._veronese import build, sections, serialize, squares
from .fourteen import commutant

K = (12, -4, 4, -12)


def constants(n):
    return [(n + 1) * (n + 2), (n - 1) * (n + 2), (n + 1) * (n - 2), (n - 1) * (n - 2)]


def four(n):
    T = constants(n)
    R = [eye(2), Matrix([[1, 0], [-2 * n, 1]])]
    A = {(1, 0): eye(2)}
    C = {(0, 1): eye(2)}
    for i, t in enumerate(T):
        g = gcd(t, 12)
        A[i, 1] = Matrix([12 // g, t // g])
        s = T[3 - i]
        h = gcd(s, 12)
        C[-1, n + 3 - i] = Matrix([s // h, 12 // h])
    return R, A, C


def magnitudes(n):
    T = constants(n)
    H = []
    for i, t in enumerate(T):
        z, r = divmod(12 * K[i], gcd(t, 12) * gcd(T[3 - i], 12))
        assert not r
        H.append(z)
    return H


def whole(P):
    # Direct integer coefficient check without fixed-width products.
    D = [[[0] * 8 for _ in range(8)] for _ in range(4)]
    for s, b, w in serialize(P):
        for i, a in enumerate(s):
            for j, u in enumerate(b):
                for k, v in enumerate(w):
                    D[i][j][k] += a * u * v
    assert D == target(4).tolist()


def identities():
    m = Symbol("m")
    T = constants(m)
    result = []
    for i in range(4):
        r = []
        for j in range(4):
            c = ((m + 3 - i - j) * T[3 - j] + (3 - m - i - j) * T[i]).expand()
            assert c == (K[i] if i == j else 0)
            r.append(int(c))
        result.append(r)
    return result


def run(times, inputs):
    rows = []
    for n in range(3, 27):
        R, A, C = four(n)
        L, B = sections(R, A, C)
        H = magnitudes(n)
        I, U = abs(int(squares(A).det())), abs(int(squares(C).det()))
        assert abs(prod(H)) == I * U
        assert sum(B.values()) == 12 and abs(int(L.det())) == (I * U) ** 2
        rows.append([n, H, I, U, int(L.det())])
    tables = Counter()
    for n in range(3, 10003):
        T = constants(n)
        possible = all(t % abs(k) == 0 for t, k in zip(T, K, strict=True))
        assert (n % 12 in (2, 10)) == possible == (abs(prod(magnitudes(n))) == 1)
        tables[abs(prod(magnitudes(n)))] += 1
    outputs = []
    for n in [10, 14, 22, 26, 34, 38, 46, 50]:
        P, L, G, B = build(*four(n))
        whole(P)
        assert L * G == eye(12)
        dims = {name: commutant(P, name) for name in ("rational", "binary")}
        assert dims == {"rational": [14, 1], "binary": [7, 4]}
        # The projective row with four incident rank-one cells is unique.
        degree = Counter(x for (x, y), b in B.items() if b)
        assert degree[(1, 0)] == 4 and sorted(degree.values()) == [2, 2, 2, 2, 4]
        q = {"n": n, "height": height(P), "dimensions": dims}
        if n in (10, 14):
            q["products"] = serialize(P)
        outputs.append(q)
    return {
        "identity": identities(),
        "small_indices": rows,
        "indices_3_to_10002": sorted(tables.items()),
        "outputs": outputs,
    }

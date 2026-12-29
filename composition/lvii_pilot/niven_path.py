"""Vertex basis for the character recurrence, two log derivatives, mirror bits."""

from itertools import product

from .niven import cyclo, divmod_monic, primitive, replay, square
from .niven_repair import centered, minus, multiply_index, smith, sparse


def action(M):
    n = len(M)
    return [
        [
            (M[i - 1][j] if i > 0 else 0) + (M[i + 1][j] if i < n - 1 else 0)
            for j in range(len(M[0]))
        ]
        for i in range(n)
    ]


def matrix(x, y, a=1, b=-1):
    return [
        [a * r + b * s for r, s in zip(R, S, strict=True)]
        for R, S in zip(x, y, strict=True)
    ]


def path(n=14):
    I = [[int(i == j) for j in range(n)] for i in range(n)]
    D = [matrix(I, I, 1, 1), action(I)]
    for _ in range(5):
        D.append(matrix(action(D[-1]), D[-2]))

    def value(t):
        R = matrix(I, I, 0, 0)
        for k, v in centered(t):
            if k >= 0:
                R = matrix(R, D[k] if k else I, 1, v)
        return R

    P, Q = value(21), value(22)
    L = matrix(P, Q)
    F = matrix(D[5], I)
    assert L == matrix(action(F), F, 1, -2)
    A, B, C = map(smith, (P, Q, L))
    assert A == [1] * 13 + [7] and B == [1] * 14
    assert C == [1] * 8 + [15] + [0] * 5

    # Restriction of power coordinates modulo (c-1) and the monic quartic.
    G = (1, -4, -4, 1, 1)
    gluing = smith([[1, *divmod_monic((0,) * j + (1,), G)[1]] for j in range(5)])
    normal = multiply_index((2, -3, 1), G)
    tangent = multiply_index((-11, 10, 30, -20, -10, 6), G)
    assert gluing == [1, 1, 1, 1, 5] and normal == [5, [5]]
    assert tangent == [5625, [5, 5, 15, 15]]
    return {
        "21": A,
        "22": B,
        "difference": C,
        "gluing": gluing,
        "normal": normal,
        "ordinary": tangent,
        "first_column": [row[0] for row in L],
    }


def jets(n):
    f = cyclo(n)

    def step(j):
        return divmod_monic([x * i**j for i, x in enumerate(f)], cyclo(6))[1]

    assert step(0) == (1, 0)
    a, b = step(1)
    u, v = step(2)
    assert 2 * a + b == len(f) - 1 and b % 2 == 0
    assert v == 2 * a * b + b**2
    return [n, a + b // 2, -b // 2, u - (a * a - b * b)]


def point_readings():
    # c=2cos(angle) and V5,V6 as integer polynomials.
    results = []
    for c in range(-2, 3):
        v, w = (c * c + c - 1) ** 2, (c - 1) ** 2
        assert (v - (1 + w) ** 2 - 9 * w) == 6 * (1 + w) * (c - 1)
        results.append([c, v, w])
    choices = [(1, 2, 3), (1, -2, 3)]

    one = ((0, 1),)
    s = square(5)
    w = square(6)
    d = minus(one, minus((), w))
    u = ((-1, 1), (0, -1), (1, 1))
    v = minus(minus(s, sparse(d, d)), sparse(((0, 9),), w))
    assert not any(primitive(11, minus(v, sparse(((0, 6),), d, u))))

    def coskey(j):
        return min(j % 11, -j % 11)

    def data(P, links):
        return tuple(coskey(i) for i in P) + tuple(
            coskey(P[i] - P[j]) for i, j in links
        )

    edges = [(0, 1), (1, 2), (2, 0)]
    all_points = [(1, 2 * s, 3 * t) for s, t in product((1, -1), repeat=2)]
    counts = []
    for r in range(4):
        counts.append(len({data(P, edges[:r]) for P in all_points}))
    assert counts == [1, 2, 4, 4]
    assert data(choices[0], []) == data(choices[1], [])
    for omit in range(3):
        assert len({data(P, edges[:omit] + edges[omit + 1 :]) for P in all_points}) == 4
    return {"exceptional": results, "triangle": counts}


def run():
    measurements = [jets(n) for n in (35, 39, 247, 259)]
    A, B, C, D = measurements
    assert A[1] == B[1] and A[2] != B[2]
    assert C[1:3] == D[1:3] and D[3] - C[3] == 5184
    return {
        "vertices": path(),
        "derivatives": measurements,
        "address": point_readings(),
    }


if __name__ == "__main__":
    replay("niven_path", run)

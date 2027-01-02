"""LXVI. Necessary conic pencil on each observed shrinking triangle."""

from fractions import Fraction as Q
from itertools import combinations as choose
from math import prod

from ._write import emit


def det(x, y, z):
    return sum(
        (x[i] * y[(i + 1) % 3] - x[(i + 1) % 3] * y[i]) * z[(i + 2) % 3]
        for i in range(3)
    )


def quadratic(T):
    x, y, z = T
    return y * y - x * z


def triangle(roots, I):
    Z = []
    A = [x * (x - sum(roots)) for x in roots]
    V = [
        [Q(a, prod(x - y for y in roots if x != y)) for a in (1, x, x * x)]
        for x in roots
    ]
    M = (0, 1, 0)
    for i, j in choose(I, 2):
        Z.append(
            [v + (A[j] - A[i]) * (a - b) for v, a, b in zip(M, V[i], V[j], strict=True)]
        )
    delta = det(*Z)
    if not delta:
        return [0]
    m = [det(*[M if j == i else z for j, z in enumerate(Z)]) / delta for i in range(3)]
    if not all(m):
        return [1]
    assert sum(m) == 1 and sum(1 / v for v in m) == 0
    F = []
    G = []
    for t in (0, 1, -1):
        U = [
            [x * a * b for x in v] for a, b, v in zip(m, (1, t, -1 - t), Z, strict=True)
        ]
        F.append(quadratic(list(map(sum, zip(*U, strict=True)))))
        G.append(sum(map(quadratic, U)))

    def poly(t):
        a, b, c = t
        return [a, (b - c) / 2, (b + c) / 2 - a]

    F, G = poly(F), poly(G)
    assert (
        sum(f * (m[0] / m[1]) ** i for i, f in enumerate(F))
        == sum(g * (m[0] / m[1]) ** i for i, g in enumerate(G))
        == 0
    )
    rank = any(F[i] * G[j] != F[j] * G[i] for i, j in choose(range(3), 2))
    return [3 if rank else 2, *[list(map(str, V)) for V in (m, F, G)]]


def run():
    data = []
    for roots in (
        (1, 2, 4, 8),
        (0, 1, 2, 3),
        (28, -7, 14, -14),
        (13, -52, 26, -26),
        (2, -5, -3, 1),
    ):
        T = [triangle(roots, I) for I in choose(range(4), 3)]
        data.append([roots, T])
        print(roots, [t[0] for t in T], flush=True)
    return data


if __name__ == "__main__":
    emit(run)

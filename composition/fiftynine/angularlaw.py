"""The second octonion action after an exact associative plane."""

from collections import Counter
from fractions import Fraction as Q
from itertools import permutations, product

import numpy as np

from ..lvi_pilot.transport import mul
from .mixed import data
from .multiply import E


def signed():
    T = data()
    F = T[T[:, 0, 2] == 1]
    # The ordered edges 45,46,47 number 15,16,17 in the upper triangle.
    R = F[:, 15:18, :3].transpose(0, 2, 1)
    assert len(R) == 48
    assert {tuple(w.ravel()) for w in R} == {
        tuple((np.eye(3, dtype=int)[list(p)] * s).ravel())
        for p in permutations(range(3))
        for s in product((-1, 1), repeat=3)
    }
    # For every frame, e3 y = (h e3) ell and ell y = h.
    controls = []
    for y in ([1, -1, -1], [1, 1, 1], [1, 1, 2], [0, 1, 2], [1, 2, 3]):
        H = R @ np.array(y)
        S = H[:, 0:1] * np.array([0, -1, 0]) + H[:, 1:2] * np.array([1, 0, 0])
        Z = np.einsum("ijk,ij->ik", R, S)
        A = np.column_stack([-H[:, 2], Z])
        assert np.array_equal(A, np.einsum("nij,i->nj", F[:, 12:15, 3:], y))
        if min(abs(t) for t in y) == 1 and max(abs(t) for t in y) == 1:
            for h, z, U in zip(H, Z, R, strict=True):
                V = np.zeros_like(U)
                for k, v in enumerate(y):
                    t = z[k] * v
                    j = 2 if not t else int(t == -h[0] * h[1])
                    V[j, k] = h[j] * v
                assert np.array_equal(U, V)
        xy = np.column_stack([H, A])
        classes = len(np.unique(xy, axis=0))
        assert (classes == 48) == (0 not in y)
        i, j = np.triu_indices(48, 1)
        n = sum(x * x for x in y)
        p = ((A[i] - A[j]) ** 2).sum(axis=1)
        q = ((H[i] - H[j]) ** 2).sum(axis=1)
        cases = []
        for c in (Q(1, 3), Q(1, 2), Q(2, 3)):
            scale = c.denominator * n
            g = (c.denominator - c.numerator) * p + c.numerator * q
            k = int(g.argmin())
            cases.append(
                [
                    str(c),
                    str(Q(int(g[k]), scale)),
                    int(i[k]),
                    int(j[k]),
                    sorted(Counter(map(int, g)).items()),
                    scale,
                ]
            )
        controls.append([y, classes, cases])
    return controls


def verify():
    e = np.eye(3, dtype=int)
    u, v, r = e
    # True right quaternion frame, h varies over a rational sphere.
    cells = []
    cases = [
        (1, 0, 3, 4, 1, 5),
        (4, 3, 3, 4, 5, 5),
        (4, 3, 4, 3, 5, 5),
        (4, 3, 0, 1, 5, 1),
        (0, 1, 0, 1, 1, 1),
    ]
    for a, c, b, d, m, n in cases:
        assert a * a + c * c == m * m and b * b + d * d == n * n
        A = a * d
        B = b * c
        assert A >= B
        values = []
        for i, j in product(range(-4, 5), repeat=2):
            h = np.array([2 * i, 2 * j, 1 - i * i - j * j])
            t = 1 + i * i + j * j
            z = mul(
                tuple(map(int, a * E[1] + c * E[4])),
                tuple(map(int, b * t * E[2] + d * (h @ E[5:]))),
            )
            assert z[0] == 0 and np.array_equal(z[1:4], a * b * t * r + c * d * h)
            w = A * np.cross(h, u) - B * t * v
            assert np.array_equal(z[5:], w) and z[4] == -A * h[0]
            rho = int(w @ w - (B * h[1]) ** 2)
            assert rho == (A * h[2] - B * t) ** 2 + (A * A - B * B) * h[1] ** 2
            assert (
                rho
                + (d * m * h[0]) ** 2
                + (c * n * h[1]) ** 2
                + (a * b * t + c * d * h[2]) ** 2
                == (m * n * t) ** 2
            )
            values.append(Q(rho, (m * n * t) ** 2))
        cells.append(
            [
                [a, c, b, d, m, n],
                len(values),
                values.count(0),
                str(min(values)),
                str(max(values)),
            ]
        )
    return cells


def run(times=None, inputs=None):
    return {"finite": signed(), "sphere": verify()}

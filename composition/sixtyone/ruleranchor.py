"""Jones, dimension and ordered offset measurements after one geometric motion."""

from itertools import combinations
from math import comb

from sympy import Matrix

from ..sixty.middle import trajectory
from .calibrations import save
from .rulermiddle import matrix


def experiment(n):
    rows, K = matrix(n)
    light = range(2 * n - 2)
    I, J = 2 * n - 2, 2 * n - 1
    choices = list(combinations(light, n - 1))
    plates = [
        s for s in choices if s not in [(0, 1, 2), (0, 1, 3), (0, 1, 4), (2, 3, 4)]
    ]

    def panel(i):
        return K[[rows.index((*s, i)) for s in plates], :]

    P, Q = panel(I), panel(J)

    def marks(s, b, i):
        order = sorted(set(range(2 * n)) - set(s) - {b}) + list(s) + [b]
        values = []
        for t in rows:
            a, c, d = [1] * (4 - n) + [int(x in t) for x in s]
            j = int(b in t)
            m = a + j + c + d
            values.append(
                [
                    a * j,
                    a * c * d,
                    int(a * j + a * c * d > 0),
                    1 + comb(m, 2) + int(m == 4),
                    trajectory(order, t),
                ]
            )
        W = Matrix(values).T
        shifted = W * Matrix.diag(*(1 + int(i in t) for t in rows)) * K
        base = W * K
        return base, shifted

    frames = []
    for b in (I, J):
        for i in (I, J):
            sensors = [[] for _ in range(5)]
            for s in plates:
                base, Y = marks(s, b, i)
                h = K[rows.index((*s, b)), :]
                u = K[rows.index((*s, i)), :]
                assert base == Matrix([0, 0, -1, 1, 4 ** (n - 1)]) * h
                assert (
                    Y[0, :].is_zero_matrix
                    and Y[1, :] == u
                    and Y[2, :] == u - (1 + int(i == b)) * h
                )
                for j, store in enumerate(sensors):
                    store.append(Y[j, :])
            ranks = [Matrix.vstack(*x).rank() for x in sensors]
            frames.append([b, i, ranks])

    def bases(M):
        result = []
        for cut in combinations(range(len(plates)), len(plates) - M.cols):
            mat = M[[k for k in range(len(plates)) if k not in cut], :]
            d = int(mat.det(method="domain-ge"))
            if abs(d) == 1:
                result.append([*cut, d])
        assert set(range(len(plates))) == set().union(*(row[:-1] for row in result))
        return result

    return {"plates": plates, "ranks": frames, "bases": [bases(P), bases(Q)]}


if __name__ == "__main__":
    save([experiment(3), experiment(4)])

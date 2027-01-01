"""One real upper and lower obstruction, with varying nonzero correlation."""

from fractions import Fraction as Q
from itertools import combinations as choose
from math import prod

from ..fiftyseven.choicesbase import past
from ..sixtythree.observations_chord import det, forest, live
from ._write import emit


def family(u):
    r = 2 * u / (1 + u * u)
    p = 1 - r * r
    h = (1 - r) ** 2 * (1 + 2 * r)
    # Choose the marked variance so that the hidden pair is rational.
    # All four other leaves have variance S, centre 1 variance c.
    c = 1 / (1 - r)
    S = 25 * c
    d = 100 / S / (p - h / p)
    assert d > 1 and (d - 1) * (p * S - 1) > 100
    Y = [d, c] + [S] * 4
    records = []
    for j in range(2, 6):

        def cov(i, k, j=j):
            if i == k:
                return Y[i] * (p if i == j else 1)
            if i in (0, j) or k in (0, j):
                return 10 if {i, k} == {0, j} else 0
            return r * (5 * c if 1 in (i, k) else S)

        D = [[cov(i, k) for k in range(6)] for i in range(6)]
        assert all(
            D[1][x] * D[1][y] == D[x][y] * (c - 1)
            for x, y in choose([i for i in range(2, 6) if i != j], 2)
        )

        def reading(L, D=D):
            return det([[D[i][k] for k in L] for i in L]) / prod(Y[i] for i in L)

        W = []
        for k in (1, 2, 4):
            E = []
            for L in choose(range(6), k):
                v = reading(L)
                normal = {1: 1, 2: 1 if 0 in L else p, 4: h if 0 in L else h * p}[k]
                if v != normal:
                    E.append([L, str(v), str(normal)])
            assert len(E) == 1
            W.append(E[0])
        assert (
            W[0][0] == (j,)
            and W[1][0] == (0, j)
            and set(W[2][0]) == set(range(6)) - {0, j}
        )
        records.append([j, W])
    return [str(r), list(map(str, Y)), records]


def run():
    return {
        "families": [family(u) for u in (Q(1, 6), Q(1, 4), Q(1, 3))],
        "old": forest(),
        "live": live(),
        "omissions": [
            [q["omit"], q["extensions"], q["left"]]
            for q in past(64, "observations_scale")["signs"]
        ],
    }


if __name__ == "__main__":
    emit(run)

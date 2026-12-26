"""Explicit common tail and middle prices for two nonadditive cuts."""

from ._trinity import Triple, tariffs


def run(times, inputs):
    L = []
    for k, (order, expect) in enumerate(
        [((2, 1, 0), [622, 622, 622, 621]), ((1, 1, 0), [1116, 1109, 1109, 1109])]
    ):
        P, d, U = list(tariffs())[k]
        G = Triple(P, d, U, True)
        rows = []
        for r in (order, order[::-1]):
            for reset in (False, True):
                T, logs = G.solve(r, reset, True)
                if r == order and not reset:
                    assert T == expect
                rows.append([r, int(reset), T, logs])
        L.append([P, d, U, rows])
    return L

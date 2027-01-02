"""A cheaper four-coordinate list. One nonzero modular minor suffices per pair."""

import numpy as np

from ..sixtyfour.pilot import P, pairs, ranks
from ._write import emit

M = [
    [1, 1, 0, 0],
    [1, 0, 0, 0],
    [1, 0, 1, 4],
    [1, 3, 1, 0],
    [1, 1, 0, 2],
    [1, 0, 1, 5],
    [1, 0, 2, 0],
    [1, 3, 0, 1],
    [1, 2, 3, 1],
]


def run():
    A = np.array(M)
    Z, need = pairs(A)
    assert np.array_equal(ranks(Z), need)
    order = [1, 3, 2, 0]
    cost = A[:, order] @ np.arange(1, 5)
    return {
        "matrix": M,
        "order": order,
        "cost": cost.tolist(),
        "total": int(cost.sum()),
        "peak": int(cost.max()),
        "prime": P,
        "ranks": np.bincount(need).tolist(),
    }


if __name__ == "__main__":
    emit(run)

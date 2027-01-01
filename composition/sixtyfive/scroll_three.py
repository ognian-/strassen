"""Transfer the compulsory divisor to three degree-nine readings of one section."""

import numpy as np

from ..sixtythree.scroll_modes import eliminate, evaluation, grid, mod
from ._write import emit
from .scroll_modes import ker


def run():
    y, w = grid(0, 1255)
    E = evaluation(w, 9)
    cols = E.shape[1]
    pool = mod(y[:, 0:1] * E)
    r, T = eliminate(np.column_stack((pool, np.eye(len(y)))), cols)
    assert r == cols == 715
    mats = []
    for i in [1, 2, 3, 5]:
        mats.append(mod(T @ mod(y[:, i : i + 1] * E)))
    out = []
    for i, j in [(0, 1), (0, 2), (0, 3), (1, 3)]:
        k = ker(mats[i])
        q, _ = eliminate(mod(mats[j] @ k), k.shape[1])
        out.append([[0, [1, 2, 3, 5][i], [1, 2, 3, 5][j]], k.shape[1], k.shape[1] - q])
    return out


if __name__ == "__main__":
    emit(run)

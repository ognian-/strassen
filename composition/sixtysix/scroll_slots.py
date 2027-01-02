"""Two unrelated erasures, keeping the six phase slopes."""

import numpy as np

from ..sixtyfive.scroll_modes import ker
from ..sixtythree.scroll_modes import eliminate, evaluation, grid, mod
from ._write import emit


def run():
    y, w = grid(0, 1200)
    good = (y[:, 0] * y[:, 1]) % 331 != 0
    y = y[good]
    E = evaluation(w[good], 9)
    n = len(y)
    r, T = eliminate(np.column_stack((E, np.eye(n))), E.shape[1])
    assert r == 715
    mats = {}
    for i in range(2, 6):
        for j in (0, 1):
            quot = y[:, i] * [pow(int(z), -1, 331) for z in y[:, j]] % 331
            mats[i, j] = mod(T @ mod(quot[:, None] * E))
    out = {}
    for d in (1, 3):
        q = [pow(79, d * i, 331) for i in (0, 6, 27, 18, 3, 13)]
        assert len(set(q)) == 6
        block = [
            mod(np.hstack(((q[1] - q[i]) * mats[i, 0], (q[i] - q[0]) * mats[i, 1])))
            for i in range(2, 6)
        ]
        k = ker(np.vstack(block[:2]))
        a, b = [mod(x @ k) for x in block[2:]]
        out[d] = [k.shape[1]] + [
            k.shape[1] - eliminate(v, k.shape[1])[0] for v in (a, b, np.vstack((a, b)))
        ]
    return {"n": n, "nullity": out}


if __name__ == "__main__":
    emit(run)

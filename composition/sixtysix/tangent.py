"""Follow all critical points along the LXV dependent 45 arc."""

import numpy as np

from ..sixtyfive.mirror import select
from ..sixtyfour.motion import E, P, inverse, jet, pivots
from ._write import emit


def run():
    z, J, h, plus, _minus, _perm, nodes, labels, rng = select(45, -1, 7)
    order = 4
    cols = list(pivots(plus[nodes]))
    assert len(cols) == len(nodes)
    cols2 = list(pivots(J[labels]))
    c = np.zeros((order + 1, 56), int)
    for i in range(3):
        c[0, E.index(tuple(6 * int(i == b) for b in range(3)))] = 1
    free = sorted(set(range(plus.shape[1])) - set(cols))
    c[1, free] = [rng.randrange(P) for _ in free]
    c[0, 28:] = c[0, :28] * h % P
    c[1, 28:] = c[1, :28] * h % P
    w = np.zeros((len(c), len(z), 4), int)
    w[0] = z

    def unit(t):
        t[1] = 1
        e = jet(w[:2], c[:2])[1]
        t[1] = 0
        return e

    c1 = c[1].copy()
    c[1] = 0
    A = np.stack([unit(w[:, :, i]) for i in range(4)], axis=2)
    B = (
        np.stack(
            [unit(c[:, i]) + (h[i] * unit(c[:, 28 + i])) for i in cols],
            axis=2,
        )
        % P
    )
    assert np.array_equal((B[:, 0] + B[:, 1] - 6 * B[:, 4]) % P, plus[:, cols])
    c[1] = c1
    U = inverse(plus[nodes][:, cols])
    V = np.stack([inverse(m[:4]) for m in A])
    for i in range(1, len(c)):
        err = jet(w[: i + 1], c[: i + 1])[-1]
        t = -U @ (err[nodes, 0] + err[nodes, 1] - 6 * err[nodes, 4]) % P
        c[i, cols] = t
        c[i, 28:] = c[i, :28] * h % P
        w[i] = (-V @ (err[:, :4] + B[:, :4] @ t)[:, :, None])[:, :, 0] % P

    e = jet(w, c)
    assert len(cols) == 23 and len(cols2) == 44
    assert not e[:, :, :4].any() and not e[:, labels].any()
    lost = [j for j in range(len(z)) if j not in labels and e[1, j, 4] == 0]
    assert len(lost) == 8
    return {
        "p": P,
        "curve": c.tolist(),
        "nodes": labels,
        "delayed": lost,
        "orders": e[:, :, 4].T.tolist(),
    }


if __name__ == "__main__":
    emit(run)

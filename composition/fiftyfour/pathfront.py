"""Exact list-size maxima for arbitrarily long paths on 32 sites."""

from math import comb

import numpy as np

from ._compass import BOARDS
from ._pathfront import compiler, compute, matrices


def panel(kind, so):
    move, all_ = matrices(kind)
    score = []
    winner = {}
    one = np.ones(32, dtype=np.int64)
    for k, (A, L) in enumerate(compute(kind, so)):
        assert int(A.max()) <= comb(31, k)
        # One repeated radius as a control.
        entry = [k, len(A), int(A[:, 0].max()), int(one[0]), int(A.sum(axis=1).max())]
        one = move[0] @ one
        for key, z in (("ordered", A[:, 0]), ("free", A.sum(axis=1))):
            i = int(z.argmax())
            w = L[i]
            v = int(z[i])
            if key not in winner or winner[key][0] < v:
                winner[key] = [v, w, A[i].tolist()]
        # A first move from a preceding block has unrestricted destination.
        t = 0
        for r, B in enumerate(all_):
            T = A @ B.T
            value = int(T.max())
            t = max(t, value)
            key = "previous"
            if key not in winner or winner[key][0] < value:
                i, j = np.unravel_index(T.argmax(), T.shape)
                winner[key] = [value, (r, *L[i]), A[i].tolist(), int(j) + 1]
        entry.append(t)
        score.append(entry)
    assert len(score) == 32
    # Replay every winner as direct counts, without state reduction.
    for key, (total, w, vec, *rest) in winner.items():
        tail = w[1:] if rest else w
        z = [1] * 32
        for r in reversed(tail):
            z = [
                sum(z[j] for j in range(i + 1, 32) if move[r - 1, i, j])
                for i in range(32)
            ]
        assert vec == z
        if key == "previous":
            assert total == sum(z[j] for j in range(32) if all_[w[0], rest[0] - 1, j])
        else:
            assert total == (z[0] if key == "ordered" else sum(z))
    return {
        "levels": score,
        "winners": winner,
        "unit": max(r[3] for r in score),
        "front": sum(r[1] for r in score),
    }


def run(times, inputs):
    with compiler() as so:
        report = {b: panel(b, so) for b in BOARDS}
    return {
        "columns": "positive_steps undominated ordered unit_from_1 free_first previous_disclosed",
        "boards": report,
    }

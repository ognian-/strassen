"""Add every cyclic linear or adjacent coordinate multiplier."""

from itertools import combinations

import numpy as np

from ..sixtythree.scroll_modes import eliminate, evaluation, grid, mod
from ._write import emit
from .scroll_modes import ker


def run():
    y, w = grid(0, 1255)
    nonzero = y[:, 0] * y[:, 1] != 0
    y = y[nonzero]
    E = evaluation(w[nonzero], 9)
    cols = E.shape[1]
    r, T = eliminate(np.column_stack((E, np.eye(len(y)))), cols)
    assert r == cols == 715
    out = []
    for degree in [1, 2]:
        base = np.eye(6, dtype=int)
        first = [
            base[i] if degree == 1 else base[i] + base[(i + 1) % 5] for i in range(5)
        ]
        first.append(degree * base[5])
        if degree == 2:
            first.extend([base[i] + base[5] for i in range(5)])
        val = np.array([np.prod(y**q, axis=1) % 331 for q in first])
        ratios = val * np.array([pow(int(x), -1, 331) for x in val[0]]) % 331
        K = ker(mod(T @ mod(ratios[1, :, None] * E)))
        residual = mod(E @ K)
        right = {
            i: mod(T @ mod(u[:, None] * residual))
            for i, u in enumerate(ratios)
            if i >= 2
        }
        rows = []
        for i in range(2, 5):
            h = ker(right[i])
            rows.append([[0, 1, i], h.shape[1]])
            others = list(range(i + 1, len(first)))
            pieces = {j: mod(right[j] @ h) for j in others}
            for n in range(1, 4):
                for rest in combinations(others, n):
                    trip = [0, 1, i, *rest]
                    if {
                        (
                            (
                                7
                                * (np.array(first[0]) - first[k])
                                @ np.array([16, 1, -2, 4, -8, 0])
                            )
                            % 3
                        )
                        for k in trip
                    } == {0, 1, 2}:
                        continue
                    if any(not z and set(u) < set(trip) for u, z in rows):
                        continue
                    q = np.vstack([pieces[j] for j in rest])
                    rank, _ = eliminate(q, h.shape[1])
                    rows.append([trip, h.shape[1] - rank])
        out.append([[x.tolist() for x in first], K.shape[1], rows])
    return out


if __name__ == "__main__":
    emit(run)

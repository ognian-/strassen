"""Frame-independent mixed product and the paid trace-bit lanes."""

from itertools import combinations

import numpy as np

from composition.fiftyseven.choicesbase import past
from composition.fiftyseven.nivenwalk import step
from composition.sixtythree.aperture import I, block, history, pull, table


def test_full_frame():
    data = past(63, "aperture")["gauges"]
    U, V = [list(map(np.array, c["mixed"])) for c in data["models"]]
    e = np.eye(8, dtype=int)

    def laws(X):
        return [pull(table(), block(r, I)) for r in X]

    basis = np.ones(3, dtype=int)
    a, b = laws(U), laws(V)
    # Right actions on the marked input include no free relative map.
    for T, k in [(a, 1), (b, 3)]:
        W = np.stack([N[1:4, 5:, 4].T for N in T])
        assert np.linalg.matrix_rank((W[1:] - W[0]).reshape(6, 3)) == (
            2 if k == 1 else 3
        )
        assert np.array_equal(T[1][1:4, 5:, 4].T @ basis, basis)
        for N in T:
            assert np.array_equal(N[:, :, 4].T @ N[:, :, 4], e)
    for mask, A, B in data["frames"]:
        G = block(A, B)
        for r in range(3):
            assert np.array_equal(pull(b[r], G), a[r]) == bool(mask >> r & 1)
    for D in [U, V]:
        assert all(np.trace(x.T @ y) == 0 for x, y in combinations(D, 2))


def test_physical_replies():
    K = past(63, "aperture")["clocks"]
    for name, L in K.items():
        for t, (price, q, counts, path) in L:
            assert sum(v[3] for v in path) == price
            assert len({d for d, *_ in path}) == len(path)
            assert all((r, b, n) in step(d, 0) and d <= t for d, n, r, b in path)
            assert sum(counts) == len(path)
            if "other" not in name:
                assert q not in {d for d, *_ in path}
            if "last" in name:
                assert q == t
            for early in [False, True]:
                cells = {}
                for h in range(8):
                    _, w, _, P, u = history(h)
                    acts = {(p, 0, 0) if early else (p, w, u) for p in P}
                    bits = [
                        (h & r).bit_count() % 2
                        for d, _, r, _ in path
                        if d <= 5 or not early
                    ]
                    if "damaged" in name and not early:
                        bits.append(u)
                    for i in range(-1, len(bits)):
                        code = tuple(x ^ (i == j) for j, x in enumerate(bits))
                        key = code, u if not early and "trusted" in name else 0
                        cells[key] = cells.get(key, acts) & acts
                assert all(cells.values())

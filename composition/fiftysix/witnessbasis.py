"""Finite occurrences versus the lattice of oriented supports."""

import json
from itertools import combinations, product
from time import perf_counter

import numpy as np
from sympy import ZZ, Matrix
from sympy.matrices.normalforms import smith_normal_decomp

from ..fiftyfive._ulamsites import rings
from ._oriented import board, hnf, shortcut
from .lagjoint import descend
from .physicalodd import segment

REQUIRES = ("physicalodd",)


def kernel(D):
    """Rows are the integral nullspace, including saturation."""
    H = hnf(D)
    if not H.rows:
        return Matrix.eye(D.shape[1])
    S, P, Q = smith_normal_decomp(H, domain=ZZ)
    assert S == P * H * Q and abs(Q.det()) == 1 and S[H.rows - 1, H.rows - 1]
    return Q[:, H.rows :].T


def basis(M, N, t):
    """M and N refer to the first of each reflection pair and common supply."""
    K = kernel(M[N == 0])
    d = K.rows
    assert d > 0
    Y = np.array(K.tolist(), dtype=np.int64)
    A = Y @ M.T
    weights = np.maximum(1, np.rint((10 / np.maximum(1, N)) ** t).astype(np.int64))
    W, R = Matrix((A * weights).tolist()).lll_transform()
    assert abs(R.det()) == 1 and W == R * Matrix((A * weights).tolist())
    U = np.array(R.tolist(), dtype=np.int64)
    hits = []
    for a in range(1, 5):
        S = np.array(
            [
                np.array([1, *s]) @ U[list(J)]
                for J in combinations(range(d), a)
                for s in product((1, -1), repeat=a - 1)
            ],
            dtype=np.int64,
        )
        T = S[np.all(abs(S @ A) <= N, axis=1)]
        hits.extend(T)
        if len(hits) < d or hnf(np.array(hits)) != Matrix.eye(d):
            continue
        idx, trace, I = descend(np.array(hits))
        solution = np.array(hits)[idx] if I is not None else np.array(hits)
        X = solution @ Y
        assert np.all(abs(X @ M.T) <= N) and hnf(X) == hnf(Y)
        return X, {"power": t, "arity": a, "trace": trace, "support_rank": d}
    raise AssertionError("bounded search incomplete")


def samples(m, hist, a, c, parity):
    _, _, orbit, _, _ = board(m)
    b = a + 255 if parity else 2 * a - 1
    count = np.zeros(1 << (2 * m), dtype=int)
    keep = {}
    if not parity:
        from ..fiftyfive._ulamsites import primes

        small = list(map(int, np.flatnonzero(primes(2 * b + 2))))
    for r, h in rings(a, b, m):
        if not parity and a >= 24576 and h % 210:
            continue
        first = (2 * r - 1) ** 2 + c
        if parity:
            y = np.arange(first, first + 8 * r, dtype=np.int64)
            for _ in range((h & -h).bit_length() - 1 + 6):
                y = shortcut(y)
            w = y & 1
        else:
            w = segment(first, 8 * r, small)
        W = (1 << np.arange(2 * m)) @ w.reshape(2 * m, h)
        O = orbit[W]
        np.add.at(count, O, 1)
        for i in np.flatnonzero(hist[O]):
            x = int(O[i])
            lst = keep.setdefault(x, [])
            if len(lst) < hist[x]:
                lst.append([r, int(i) + 1, int(W[i])])
    return count, keep


def run(times, inputs):
    result = {}
    old = json.loads((inputs / "physicalodd.json").read_text())["14"]["bands"]
    m = 7
    _, C, _, reps, pairs = board(m)
    M = C[pairs[:, 0]]
    for a, c, parity, t in (
        (6144, 1, False, 2),
        (12288, 1, False, 0),
        (24576, 1, False, 0),
        *((a, c, True, 2) for a in (4096, 5120) for c in (1, 2)),
    ):
        key = f"{a}/{c}/" + ("shortcut6" if parity else "prime")
        row = old[str(a)]["table"][key.split("/", 1)[1]]
        stamp = perf_counter()
        occ = np.zeros(len(C), dtype=np.int64)
        if parity:
            occ, _ = samples(m, occ, a, c, parity)
        else:
            occ[reps] = row["histogram"]
        N = occ[pairs].min(axis=1)
        X, info = basis(M, N, t)
        assert info["support_rank"] == row["support"][1]
        needed = np.zeros(len(C), dtype=np.int64)
        needed[reps] = abs(C[reps] @ X.T).max(axis=1)
        counts, bank = samples(m, needed, a, c, parity)
        assert np.array_equal(counts[reps], occ[reps])
        assert all(len(bank.get(int(x), [])) == needed[x] for x in reps)
        result[key] = {
            **info,
            "basis": X.tolist(),
            "sizes": (abs(M @ X.T).sum(axis=0)).tolist(),
            "labels": sorted(bank.items()),
        }
        times[key] = perf_counter() - stamp
    return result

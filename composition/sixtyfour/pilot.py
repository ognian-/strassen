"""Small nonnegative reports with a data coordinate or interleaved calibration."""

from itertools import combinations
from random import Random

import numpy as np

PANEL = [
    [1, 37, 0, 0],
    [1, 1, 5, 9],
    [1, 4, 9, 1],
    [1, 17, 1, 6],
    [1, 1, 5, 6],
    [1, 8, 10, 4],
    [1, 7, 3, 5],
    [1, 3, 5, 3],
    [1, 21, 2, 5],
    [1, 3, 12, 1],
]
from ._write import emit

P = 1000003


def ranks(A):
    a = A % P
    b = np.arange(len(a))
    r = np.zeros(len(a), dtype=int)
    for k in range(a.shape[2]):
        # A pivot eliminates its column in every other row, and is then removed.
        i = (a[:, :, k] != 0).argmax(1)
        v = a[b, i]
        t = v[:, k]
        r += t != 0
        a = (
            a * np.where(t, t, 1)[:, None, None] - a[:, :, k, None] * v[:, None, :]
        ) % P
    return r


def pairs(M):
    seq = np.array(list(combinations(range(len(M)), 7)))
    i, j = np.triu_indices(len(seq))
    A, B = M[seq[i]], M[seq[j]]
    E = B - A
    need = 4 + np.minimum(3, np.count_nonzero(seq[i] != seq[j], axis=1))
    return np.concatenate([A, E[:, :, 1:]], axis=2), need


def check(M):
    A, need = pairs(M)
    r = ranks(A)
    return int(np.count_nonzero(r != need))


def trial(n, size, seed):
    rng = Random(seed)
    return np.array([[1] + [rng.randint(0, size) for _ in range(3)] for _ in range(n)])


def run():
    data = {}
    for n in [9, 10]:
        M = np.array(PANEL[-n:])
        assert not check(M)
        _A, need = pairs(M)
        data[str(n)] = {
            "matrix": M.tolist(),
            "costs": (M @ np.array([4 if n == 9 else 1, 1, 2, 3])).tolist(),
            "ranks": np.bincount(need).tolist(),
            "failed": check(M),
        }
    data["failed_sufficient_tests"] = check(trial(10, 11, 1))
    return data


if __name__ == "__main__":
    emit(run)

"""Price a five-position carry with its true site partitions."""

from itertools import combinations, product
from random import Random

import numpy as np

from .wirecarry import corrected, left, letters
from .wireminimal import rank
from .wireprices import certificate
from .wireseven import groups


def bank(shape):
    X = np.array(list(product(*(range(n) for n in shape))))
    u = [[(t == j).astype(int) for j in range(1, n)] for t, n in zip(X.T, shape)]
    A = np.vstack(
        [
            np.ones(len(X), dtype=int),
            *[t for k in u for t in k],
            *[v * w for r, s in combinations(u, 2) for v, w in product(r, s)],
        ]
    )
    return X, A


def core(X, A):
    aa = [(0, 1), (0, 1, 3), (0, 1, 5, 0), (0, 1, 3, 4), (0, 1, 3, 4)]
    g = sum(np.array(a)[v] for a, v in zip(aa, X.T)) - 2
    J = [i for i in np.flatnonzero(g % 7 == 0).tolist() if X[i, 2] < 3]
    F = g[J] // 7
    H = A[:, J]
    assert len(J) == 44 and rank(H) == 43 and np.array_equal(49 * F, 7 * g[J])
    z = left(np.vstack([H, F]))[0][:, -1]
    assert not (H @ z % 7).any() and F @ z % 7 == 1
    S = [i for i, v in zip(J, z) if v]
    T = S + [i for i, v in zip(J, z) if not v][:3]
    assert len(S) == 36 and rank(A[:, S]) == 35 and rank(A[:, T]) == 38
    return {
        "core": S,
        "charge": list(map(int, z[z != 0])),
        "last": T,
        "certificate": corrected(np.vstack([A[:, T], g[T] // 7]), 5),
    }


def run(times, inputs):
    result = []
    rng = Random(705415)
    for k in range(4):
        shape = [2, 3] + [4] * (3 - k) + [2] * k
        X, A = bank(shape)
        if not k:
            last = core(X, A)
            S = last["last"]
        else:
            S = []
        remain = sorted(set(range(len(X))) - set(S))
        for trial in range(1, 10001):
            rng.shuffle(remain)
            batches = [remain[i : i + len(A)] for i in range(0, len(remain), len(A))]
            if all(rank(A[:, q]) == len(q) for q in batches):
                break
        else:
            raise RuntimeError(shape)
        assert sorted(S + [j for g in batches for j in g]) == list(range(len(X)))
        sizes = list(map(len, batches)) + ([len(S)] if S else [])
        assert sizes[:-1] == [len(A)] * (len(sizes) - 1)
        result.append(
            {
                "shape": shape,
                "trial": trial,
                "batches": batches,
                "records": [corrected(A[:, q], 5) for q in batches],
                "loads": sizes,
            }
        )
    P = (2, 2, 2)
    Q = (3, 3)
    W = (4, 2)
    prices = certificate([groups(g) for g in [P, Q, W, W, W]], 2)
    assert prices["first"]["loads"] == result[0]["loads"]
    return {
        "profiles": result,
        "last": last,
        "prices": prices,
        "physical": letters((P, Q, W)),
    }

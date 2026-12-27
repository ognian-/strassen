"""The ten-bit onset and an eight-bit zero set which interpolates all larger sizes."""

from collections import Counter
from itertools import product
from random import Random

import numpy as np

from .wirecarry import corrected
from .wireminimal import quadratic, rank
from .wireprices import certificate
from .wireseven import groups


def params(n):
    r = 1 + n * (n + 1) // 2
    b, m = divmod(2**n, r)
    return [n, r, b, m, 14 <= m <= r - n]


def main(n):
    R = np.array(list(product(range(2), repeat=n)))
    M = quadratic(R)
    w = R[:, :8] @ (1, 1, 1, 1, 3, 3, 3, 1) - 3
    I = [i for i, k in enumerate(w) if not k % 7]
    T = [i for i in I if R[i, 7:].sum() == 0]
    assert len(T) == 14 and len(I) == 33 * 2 ** (n - 8)
    A = M[:, I]
    F = w[I] // 7
    assert (7 * w[I] == 49 * F).all()
    B = np.vstack([A, F])
    assert rank(A) == len(M) - n - 1 and rank(B) == len(M) - n
    size = 14
    assert rank(M[:, T]) == 13 and rank(np.vstack([M[:, T], w[T] // 7])) == size
    for i in I:
        if i not in T and rank(np.vstack([M[:, [*T, i]], w[[*T, i]] // 7])) > size:
            T.append(i)
            size += 1
        if size == len(M) - n:
            break
    assert len(T) == len(M) - n
    return R, M, w, T


def run(times, inputs):
    # All binary positions are physical pairs, including the last one.
    _, _, _, Q = main(8)
    assert len(Q) == 29
    _, M, f, T = main(10)
    S = T[:16]
    assert rank(M[:, S]) == 15
    carry = corrected(np.vstack([M[:, S], f[S] // 7]))
    rng = Random(7054100)
    remain = sorted(set(range(1024)) - set(S))
    for trial in range(1, 1001):
        rng.shuffle(remain)
        batches = [remain[i : i + 56] for i in range(0, len(remain), 56)]
        if all(rank(M[:, g]) == 56 for g in batches):
            break
    else:
        raise ArithmeticError("no complete draw")
    assert len(batches) == 18 and sorted(S + [j for g in batches for j in g]) == list(
        range(1024)
    )
    records = [corrected(M[:, g]) for g in batches]
    c = certificate([groups((2, 2, 2))] * 10, 2)
    assert c["first"]["loads"] == [56] * 18 + [16]
    table = [params(i) for i in range(1, 1025)]
    return {
        "eight": Q,
        "ten": T,
        "last": S,
        "carry": carry,
        "trial": trial,
        "batches": batches,
        "records": records,
        "price": c,
        "lengths": table[:24],
        "through_1024": sorted(
            Counter(
                "small" if m < 14 else "large" if m > r - n else "works"
                for n, r, b, m, v in table
            ).items()
        ),
    }

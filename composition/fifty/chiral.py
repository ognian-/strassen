"""Simultaneous evaluation in the three tariff variables."""

from itertools import product

import numpy as np

from ..fortyeight.chiral import solve


def compare(pool, A, B):
    X = np.array(
        list(product([0, 1, 2, 4, 8, 16, 32, 64, 128, 256], range(18), range(18))),
        dtype=int,
    )
    from functools import cache

    @cache
    def at(i):
        op, t = pool[i]
        if not op:
            return t[0] + X @ t[1:]
        return (np.minimum if op < 0 else np.maximum).reduce([at(j) for j in t])

    D = at(A[-1]) - at(B[-1])
    j = D.argmax()
    return [
        len(pool),
        int(D.min()),
        int(D.max()),
        X[j].tolist(),
        int(at(A[-1])[j]),
        int(at(B[-1])[j]),
    ]


def run(times, inputs):
    return [
        [x, d, solve((2,), 4, 0, (x, d), inspect=compare)]
        for x in (0, 1)
        for d in (1, 4, 9, 17)
    ]

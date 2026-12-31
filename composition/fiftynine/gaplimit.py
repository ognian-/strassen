"""Squeeze six long preview games between two exact integer potentials."""

import numpy as np

from .publicgaps import L, grammar, orbits, price, transitions


def stepper(gaps, allow, scale=1):
    S, A = grammar(L)
    E = transitions(orbits(L)[0], gaps, False)
    U, V = np.array(
        [
            (i, j)
            for i, (_, a, *_) in enumerate(E)
            for j, (b, *_) in enumerate(E)
            if a == b
        ]
    ).T
    G = np.searchsorted(U, np.arange(len(E)))
    table = np.array(A)
    cost = scale * np.array([r[3] for r in E])[:, None]

    def prices(w):
        def val(i, j):
            return E[i][2] if w == 1 else 256 * E[i][2] + E[j][2]

        return scale * np.array(
            [
                [
                    [
                        price(q, val(i, j), w, t)
                        if w == 1 or allow or not E[i][2]
                        else 1000
                        for t in range(10)
                    ]
                    for _, q in S
                ]
                for i, j in zip(U, V, strict=True)
            ]
        )

    one, two = prices(1), prices(2)
    I = V[:, None, None]

    def step(H):
        X, Y = H
        v = np.minimum((one + X[I, table]).min(axis=2), (two + Y[I, table]).min(axis=2))
        return np.stack(
            (
                np.maximum.reduceat(v, G, axis=0) - cost,
                np.maximum.reduceat(X[V], G, axis=0) - cost,
            )
        )

    return np.zeros((2, len(E), len(S)), dtype=np.int64), step


def certificate(lower):
    from collections import deque

    gaps = (0, 3) if lower else (0, 1, 3)
    p, q = 215, 61
    X, T = stepper(gaps, lower, scale=q)
    history = deque([X], maxlen=q)
    for k in range(1, 2700):
        Y = T(history[-1]) - p
        if k >= q:
            shift = Y - history[0]
            if (lower and shift.min() >= 0) or (not lower and shift.max() <= 0):
                H = (np.max if lower else np.min)(history, axis=0)
                H = H - H.min()
                slack = T(H) - p - H
                if not lower:
                    slack = -slack
                assert slack.min() >= 0
                return {
                    "gaps": gaps,
                    "lower": lower,
                    "date": k,
                    "period": q,
                    "rise": p,
                    "bound": int(H.max()),
                    "strict": int(np.count_nonzero(slack)),
                    "potential": H.tolist(),
                }
        history.append(Y)
    raise AssertionError("insufficient horizon")


def run(times, inputs):
    return [certificate(lower) for lower in (True, False)]

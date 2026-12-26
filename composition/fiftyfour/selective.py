"""Exact label exceptions to a common intact operation, tested on physical factors."""

from functools import cache

import numpy as np

from ._writecost import bases, binary, costs, junction, legs, placement, terminal
from .splitmixtures import CASES


@cache
def selective(c):
    h = len(c)
    moves, jump = junction(h)
    n = len(jump)
    S = np.array(c)
    words, X, Y = bases(h)
    slots = {k: i for i, k in enumerate(words)}
    data = costs(c).copy()
    d, C = data[15]
    p = d.copy()
    act = np.full((n, len(moves), n), -1)
    for x in range(n):
        for a, (i, j) in enumerate(moves):
            trans = np.outer(Y[x, i], X[x, :, j])
            if trans[S[:, None] != S].any():
                continue
            L = np.eye(h, dtype=int) ^ trans
            assert np.array_equal(L @ L % 2, np.eye(h))
            for r, M in enumerate(X):
                t = slots[binary(L @ M)]
                act[x, a, r] = t
                p[x, r, t] = min(p[x, r, t], C[x, a, r])
    assert np.array_equal(p, p.transpose(0, 2, 1))
    for j in range(n):
        p = np.minimum(p, p[:, :, j, None] + p[:, None, j, :])
    data[15] = (p, np.where(act < 0, C, 0))
    return data, act


def actual(c, act):
    h = len(c)
    moves, jump = junction(h)
    V = 0
    for s, W, B in legs(c):
        for a, (i, j) in enumerate(moves):
            w, b = W.copy(), B.copy()
            for k in (h, 3 * h):
                w[:, :, k + i] ^= w[:, :, k + j]
                b[:, :, :, k + j] ^= b[:, :, :, k + i]
            new = (w @ b) % 2
            old = (W @ B) % 2
            fixed = (new == old).all(axis=(2, 3))
            if s != 15:
                assert np.array_equal(w[fixed], W[fixed]) and np.array_equal(
                    b[fixed], B[fixed]
                )
                continue
            for x in range(len(jump)):
                ok = act[x, a, 0] >= 0
                assert (fixed[x] == ok).all()
                if not ok:
                    continue

                def products(R, S):
                    return sorted(
                        (bytes(u), bytes(v)) for u, v in zip(R.T, S, strict=True)
                    )

                for p, q in enumerate(act[x, a]):
                    assert products(W[x, q], B[x, q]) == products(w[x, p], b[x, p])
                    V += 1
    return V


def obligations(c):
    data, act = selective(c)
    Z = placement(c)
    _, link = junction(len(c))
    T = [terminal(data, Z, x) for x in range(len(link))]
    for x, L in enumerate(link):
        for a, y in enumerate(L):
            v = act[x, a] if act[x, a, 0] >= 0 else np.arange(len(link))
            P = [t[x, a] for d, t in data.values()]
            yield (
                x,
                a,
                int(y),
                P,
                T[x],
                [w[v] if s == 15 else w for s, w in zip(data, T[y], strict=True)],
            )


def run(times, inputs):
    result = []
    for name in CASES:
        c = tuple(map(int, name))
        data, act = selective(c)
        d = data[15][0]
        D = costs(c)[15][0]
        assert np.all(d <= D)
        top = -10000
        losses = 0
        for x, a, y, P, U, V in obligations(c):
            change = sum(
                (v - w - t[:, None]).max(0) for v, w, t in zip(U, V, P, strict=True)
            )
            losses += int((change > 0).sum())
            top = max(top, int(change.max()))
        result.append(
            [
                name,
                actual(c, act),
                int(np.count_nonzero(d < D)),
                int(np.max(D - d)),
                losses,
                top,
            ]
        )
    return {"changes": result}

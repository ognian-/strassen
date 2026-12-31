"""Minimum skipped dates revealing a loss of distance on any prefix."""

from functools import cache

import numpy as np

from ._conceal import price
from .retune import cut, set_up
from .shortmark import candidates
from .together import masks

UNIVERSE = (1 << 30) - 1
INFTY = 31


@cache
def schedule(n):
    w = (1 << n) - 1
    return (w, *((UNIVERSE ^ m) * ((1 << 30) + 1) & w for m in masks()))


def allowance(h, n):
    """Return None if all scheduled subruns preserve the distance."""
    assert 0 < n < 60
    w, *C = schedule(n)
    H = h * ((1 << 30) + 1) & w
    E = w ^ H
    u = E.bit_count()
    if any((e & E) == E for e in C):
        return None
    a, b, c, d = (max(0, e.bit_count() + 1 - u) for e in C[:4])
    x = (H & C[0] & C[2]).bit_count()
    y = (H & C[1] & C[3]).bit_count()
    return a + b + max(c - x, 0) + max(d - y, 0)


def witness(h, n):
    w, *C = schedule(n)
    H = h * ((1 << 30) + 1) & w
    u = n - H.bit_count()
    skip = 0
    for i in range(4):
        S = C[i] & H & ~skip
        k = max(0, (C[i] & ~skip).bit_count() + 1 - u)
        for _ in range(k):
            assert S
            e = min(
                (j for j in range(n) if S >> j & 1),
                key=lambda j: (-sum(c >> j & 1 for c in C), j),
            )
            S ^= 1 << e
            skip |= 1 << e
    assert skip.bit_count() == allowance(h, n)
    assert (H & ~skip).bit_count() < min((w & ~s & ~skip).bit_count() for s in C)
    return [j + 1 for j in range(n) if skip >> j & 1]


@cache
def loss(h):
    E = [m & ~h for m in masks()]
    if not all(E):
        return (INFTY, 0)
    start = max((x & -x).bit_length() for x in E)
    best = (INFTY, 0)
    for n in range(start, 60):
        k = allowance(h, n)
        best = min(best, (k, n))
        if not k:
            break
    assert best[0] <= 28
    return best


def first(Y, i, j, L, R, d):
    H = (Y[i][L] != Y[j][R]) @ (1 << np.arange(30))
    bad = H >= 0
    for m in masks():
        bad &= (H & m) != m
    for row in np.flatnonzero(bad):
        h = int(H[row])
        budget, n = loss(h)
        if budget > d:
            continue
        only = h | (UNIVERSE ^ ((1 << min(30, n)) - 1))
        for t in range(min(30, n)):
            if not ((only >> t) & 1) and loss(only | (1 << t))[0] <= d:
                only |= 1 << t
        return [i, j, int(row), [t for t in range(30) if not only >> t & 1]]


def test(X, L, R, w, k, d):
    Y = X @ w
    S = [Y] + [Y - u * x for x, u in zip(X.T, w, strict=True)]
    names = [0, *(j + 1 for j, u in enumerate(w) if u)]
    blocks = []
    proof = []
    for i in names:
        fail = first(S, i, i, L, R, d)
        if fail:
            return None, [fail]
    if k < len(names):
        for i in names:
            for j in names:
                if i == j:
                    continue
                fail = first(S, i, j, L, R, d)
                if fail:
                    proof.append(fail)
                    blocks.append(fail[:3])
                    if len(price(blocks)) > k:
                        return None, proof
        B = [[u for u in g if u in names] for g in price(blocks)]
    else:
        B = [[i] for i in names]
    next(c for c in B if 0 in c).extend(u for u in range(9) if u not in names)
    return [sorted(c) for c in B if c], proof


def profile(board, low, k, f):
    X, L, R = board
    s = 8 * low
    rules = []
    archive = []
    passes = []
    history = []
    new = True
    for d in range(29):
        while True:
            if new:
                V = f(s)
                history.append([s, d, len(V)])
                for D in rules:
                    V = V[(V @ D.T != 0).any(axis=1)]
                new = False
            if len(V) == 0:
                s += 1
                assert s <= 22
                new = True
                continue
            group, proof = test(X, L, R, V[0], k, d)
            if group:
                here = [s, V[0].tolist(), group]
                if not passes or passes[-1][1:] != here:
                    passes.append([d, *here])
                break
            D = np.vstack([cut(q, X, L, R) for q in proof])
            D = D[np.any(D != 0, axis=1)]
            assert len(D) and not (D @ V[0]).any()
            rules.append(D)
            archive.append([d, proof])
            V = V[(V @ D.T != 0).any(axis=1)]
    return {
        "low": low,
        "names": k,
        "passes": passes,
        "lower": archive,
        "history": history,
    }


def run(times=None, inputs=None):
    board = set_up()
    data = []
    for low in (0, 1):

        @cache
        def supply(s, low=low):
            return np.array(list(candidates(s, low)), np.int64)

        for k in (9, 3, 2, 1):
            data.append(profile(board, low, k, supply))
        supply.cache_clear()
    return data

"""Effective coordinate divisors on the last degree-377 block."""

from itertools import combinations

import numpy as np

from ..sixtythree.scroll_modes import A, eliminate, evaluation, grid, mod
from ._write import emit


def powers(d, b):
    b = [0] + list(b) + [(d - sum(b)) % 33]
    x = (np.array(b) + np.arange(33)[:, None] * np.array(A)) % 33
    p = ((2 * x) + np.column_stack((np.roll(x[:, :5], 1, axis=1), x[:, 5]))) // 33
    m = (d - x.sum(1)) // 33
    return p, m


def ker(a):
    t = a.shape[1]
    _r, z = eliminate(np.column_stack((a.T, np.eye(t))), a.shape[0])
    return z.T


def op(d, ms, n=955):
    y, w = grid(0, n)
    g = np.random.default_rng(12843).choice(331**2, n, replace=False)
    z, t = divmod(g, 331)

    def basis(d):
        cols = []
        a = np.ones(len(y), dtype=int)
        for i in range(d + 1):
            b = a
            for j in range(2 * d + 1 - i):
                cols.append(b)
                b = b * t % 331
            a = a * z % 331
        return np.array(cols, dtype=float).T

    H = basis(d)
    T = {}
    for m in set(ms):
        E = evaluation(w, m)
        r, a = eliminate(np.column_stack((E, np.eye(n))), E.shape[1])
        assert r == E.shape[1]
        T[m] = a

    def mm(q, m):
        u = np.ones(n, dtype=int)
        for i, x in enumerate(q):
            for _ in range(x):
                u = u * y[:, i] % 331
        return mod(T[m] @ mod(u[:, None] * H))

    return mm


def run():
    p, m = powers(377, [24, 12, 18, 15])
    L = np.full(6, 2)
    D = int((3 * m + p.sum(1)).max() - L.sum())
    assert D == 20 and np.all(p <= L)
    ix = [1, 4, 5, 8, 19, 11, 26, 10, 14, 23, 20, 29, 17, 31, 32]
    assert set(ix) == set(np.flatnonzero(m == 8))
    # Check that every pair of y coordinates has finite common zeros on S.
    from ..sixtyone.traces import finite_block, scrolls

    for i, j in combinations(range(5), 2):
        cut = [{tuple(sorted((k, h))): 1} for k in (i, j) for h in range(5)]
        finite_block(scrolls(0)[0] + cut, 3)
    mks = op(D, [8])
    by = {int(i): mks(L - p[i], m[i]) for i in ix}
    a, b, c = ix[:3]
    a1, a2 = ker(by[a]), ker(by[b])
    z = ker(mod(by[c] @ np.column_stack((a1, a2))))
    u, v = mod(a1 @ z[: a1.shape[1]]), mod(a2 @ z[a1.shape[1] :])
    rest = {}
    cases = []
    for diff in range(1, 17):
        if diff == 11:
            continue

        def at(i, d=diff):
            return pow(79, i * d, 331)

        for j in range(6):
            assert len({at(i) for i in range(33) if p[i, j] == 2}) >= 2
        live = np.eye(z.shape[1])
        seq = []
        for i in ix[3:]:
            if i not in rest:
                rest[i] = mod(by[i] @ u), mod(by[i] @ v)
            l = (at(b) - at(i)) * pow(at(b) - at(c), -1, 331) % 331
            r = (at(i) - at(a)) * pow(at(c) - at(a), -1, 331) % 331
            x, y = rest[i]
            w0 = mod(l * x + r * y)
            k = ker(w0 if not seq else mod(w0 @ live))
            seq.append([i, k.shape[1]])
            if not k.shape[1]:
                break
            live = mod(live @ k)
        cases.append([diff, seq])
    return {
        "modes": [[i, (L - p[i]).tolist()] for i in ix],
        "first": [a1.shape[1], a2.shape[1], z.shape[1]],
        "classes": cases,
    }


if __name__ == "__main__":
    emit(run)

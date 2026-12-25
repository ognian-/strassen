"""First strict Walsh support drop. Two orders of physical priorities."""

from collections import Counter
from itertools import permutations

import numpy as np

from .maskpolicy import walsh


def parity(k):
    z = np.arange(1 << k)
    out = np.zeros_like(z)
    for i in range(k):
        out |= (z & 1) << i
        z = np.where(z & 1, 3 * z + 1, z) // 2
    return out


def graph(k, v):
    x = np.arange(len(v))
    a = np.bitwise_count(v ^ np.roll(v, -1))
    steps = int(a.sum())
    peak = int(a.max())
    flips = 0
    worst = 0
    for i in range(k):
        d = np.bitwise_count(v ^ v[x ^ (1 << i)])
        flips += int(d.sum())
        worst = max(worst, int(d.max()))
    return [flips, steps, worst, peak]


def spectrum(address, s):
    t = np.zeros_like(s)
    t[address] = s
    assert (t != 0).all()
    w = walsh(t)
    return [int(np.count_nonzero(w)), int(np.abs(w).max())]


def double(U):
    m = len(U)
    q = m | m // 2
    L = U.copy()
    L[-1] ^= q
    return np.concatenate((L, L ^ q))


def active(k, U):
    M = 1 << (k - 1)
    n = 2 * M
    C = parity(k)
    s = 1 - 2 * (C >> (k - 1))
    h = s[:M]
    assert (s[M:] == -h).all()
    W = walsh(h.copy())
    assert (W % 4 == 2).all()
    z = (W // 2) * (np.abs(W) == 2)
    count = int(np.count_nonzero(z))
    removed = (count + h * walsh(z.copy())) // 2
    u = int(removed.argmax())
    assert int(removed[0]) > 0
    trials = []
    for i in (0, M - 1, u):
        address = np.arange(n)
        address[i] ^= M
        address[M + i] ^= M
        stat = spectrum(address, s)
        assert stat[0] == M - int(removed[i])
        c = graph(k, address)
        assert c == [
            n * k + 4 * (k - 1),
            2 * n - 2 + 4 * int(i not in (0, M - 1)),
            2,
            k - int(i in (0, M - 1)),
        ]
        trials.append([i, stat, c])
    spec = spectrum(U, s)
    budget = graph(k, U)
    assert spec[0] < M and budget == [(2 * k - 1) * n, n, 2, 1]
    return [
        k,
        count,
        int(removed.min()),
        int(removed.max()),
        int((removed == 0).sum()),
        trials,
        spec,
        budget,
    ]


def all8():
    k = 3
    x = np.arange(8)
    s = 1 - 2 * (parity(3) >> 2)
    V = np.array(list(permutations(range(8))), dtype=np.int64)
    A = V.argsort(axis=1)
    signal = s[A].T.copy()
    H = walsh(signal)
    support = np.count_nonzero(H, axis=0)
    cost = np.bitwise_count(V ^ np.roll(V, -1, axis=1)).sum(axis=1)
    f = sum(np.bitwise_count(V ^ V[:, x ^ (1 << i)]).sum(axis=1) for i in range(k))
    p = support < 4
    m = int(f[p].min())
    return [
        int(p.sum()),
        m,
        int(cost[p & (f == m)].min()),
        int(f[p & (cost == 8)].min()),
    ]


def permutations4():
    k = 4
    s = 1 - 2 * (parity(k)[:8] >> 3)
    v = np.array(list(permutations(range(8))))
    h = walsh(s[v].T.copy())
    assert (h % 4 == 2).all()
    return sorted(Counter(np.abs(h).max(axis=0).tolist()).items())


def run(times, inputs):
    log = []
    U = np.array([0, 1, 3, 7, 5, 4, 6, 2])
    for k in range(3, 21):
        if k >= 4:
            U = double(U)
        log.append(active(k, U))
    return {"rows": log, "all8": all8(), "lower8": permutations4()}

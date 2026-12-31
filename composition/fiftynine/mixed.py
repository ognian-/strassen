"""Integer action menus for the finite signed transports of the octonions."""

from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import isqrt

import numpy as np

from .multiply import signed

P, QI = np.triu_indices(7, 1)


@cache
def items(n, t):
    b = isqrt(n)
    out = []
    for a in product(range(-b, b + 1), repeat=2 * t):
        z = sum(x * x for x in a)
        if z > 0 and z <= n and next(x for x in a if x) > 0:
            out.append((z, a))
    return sorted(out)


def designs(n, t):
    letters = items(n - 3, t)

    def more(d, k, w):
        if not d:
            if len(w) < 4:
                return
            prev = 0
            for i in range(0, t * 2, 2):
                x = sum(r[i] * r[i + 1] for r in w)
                y = sum(r[i] * r[i] for r in w)
                z = sum(r[i + 1] * r[i + 1] for r in w)
                if not y or x < 0 or 2 * x > y or y > z or y + z < prev:
                    return
                prev = y + z
            yield w
        elif len(w) < 7:
            for j in range(k, len(letters)):
                price, row = letters[j]
                if price > d:
                    break
                yield from more(d - price, j, w + [row])

    yield from more(n, 0, [])


@cache
def data():
    return signed()[:, P, QI]


def unpack(w, t):
    X = np.array(w + [(0,) * (2 * t)] * (7 - len(w))).T
    return list(zip(X[::2], X[1::2], strict=True))


def coef(a, b):
    return a[..., P] * b[..., QI] - b[..., P] * a[..., QI]


def search(n, t):
    code = data() @ ((2 * n + 1) ** np.arange(7, dtype=np.int64))
    assert 2 * (2 * n + 1) ** 7 < 2**63

    def score(ws):
        X = np.array(
            [p + [(0,) * (2 * t)] * (7 - len(p)) for p in ws], np.int64
        ).transpose(2, 0, 1)
        vals = [coef(a, b) @ code.T for a, b in zip(X[::2], X[1::2], strict=True)]
        order = np.lexsort(vals, axis=1)
        distinct = np.zeros((len(ws), 479), bool)
        for v in vals:
            q = np.take_along_axis(v, order, axis=1)
            distinct |= q[:, 1:] != q[:, :-1]
        return distinct.sum(axis=1) + 1

    best = 0
    count = 0
    good = []

    def step(ws):
        nonlocal best, count
        if not ws:
            return
        sc = score(ws)
        count += len(ws)
        best = max(best, int(sc.max()))
        for i in np.flatnonzero(sc == 480):
            good.append(ws[i])

    batch = []
    for w in designs(n, t):
        batch.append(w)
        if len(batch) == 1200:
            step(batch)
            batch = []
    step(batch)
    return [n, count, best, len(good)], good


def margin(w):
    # Squared distance in the maximum over normalized Euclidean replies.
    ix, jx = np.triu_indices(480, 1)
    d = np.zeros_like(ix)
    single = []
    for a, b in unpack(w, len(w[0]) // 2):
        v = np.einsum("npk,p->nk", data(), coef(a, b))
        norm = int(a @ a) * int(b @ b)
        gap = ((v[ix] - v[jx]) ** 2).sum(axis=1)
        single.append((gap, norm))
    from math import lcm

    m = lcm(*(x for g, x in single))
    for g, x in single:
        d = np.maximum(d, g * (m // x))
    i = d.argmin()
    return [str(Q(int(d[i]), m)), int(ix[i]), int(jx[i]), w]


def run(times, inputs):
    result = []
    for t, bound in ((1, 25), (2, 13)):
        rows = []
        found = {}
        for n in range(4, bound + 1):
            stat, w = search(n, t)
            rows.append(stat)
            for k in sorted(set(map(len, w))):
                if str(k) not in found:
                    found[str(k)] = [n, [margin(y) for y in w if len(y) == k]]
            if t == 2 and found:
                break
        result.append({"t": t, "prices": rows, "first": found})
    return result

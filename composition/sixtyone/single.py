"""Minimum section on a single lifted scroll. Every kernel character, degrees to 51."""

from collections import Counter
from itertools import combinations_with_replacement

import numpy as np

from ._write import emit
from .scroll_restrict import C, P, reduce_k
from .scroll_surface import setup


def profiles(n):
    row = (16, -8, 4, -2, 1)
    B = [row[-i:] + row[:-i] for i in range(5)] + [(0,) * 5]
    return {
        tuple(t.count(i) for i in range(6)): tuple(
            -sum(B[i][j] for i in t) for j in range(5)
        )
        for t in combinations_with_replacement(range(6), n)
        if t.count(5) <= 2
    }


def box(t):
    return all(0 <= 2 * a + b for a, b in zip(t, t[1:] + t[:1], strict=True))


def chambers(n, cols, limit=51):
    s = set()
    for e in cols.values():
        new = {tuple(map(max, u, e)) for u in s}
        new.add(e)
        s.update(z for z in new if sum(z) <= limit - 11 * n)
    return len(s), sorted(t for t in s if box(t))


def points(sign):
    data = setup(sign)
    assert C * C % P == reduce_k(data["C2"])
    d, h = [reduce_k(data[k]) for k in ("d", "h")]
    ci, ri, si = [reduce_k(1 / data[k]) for k in ("c", "r", "s")]
    M = [[reduce_k(x) for x in row] for row in data["M"]]
    for z in range(5):
        for t in range(9):
            v = (ci * t, C * (z - h * t * t), C * (t * z - d), ri, si * t * t)
            y = [sum(x * b for x, b in zip(row, v, strict=True)) % P for row in M]
            yield y + [v[0] % P]


def evaluation(cols, sign):
    pts = np.array(list(points(sign)), dtype=np.int64)
    a = np.ones((len(cols), len(pts)), dtype=np.int64)
    for i, c in enumerate(cols):
        for j, s in enumerate(c):
            for _ in range(s):
                a[i] = a[i] * pts[:, j] % P
    return a


def deficit(matrix):
    a = matrix.copy()
    k = 0
    for v in a:
        nz = np.flatnonzero(v)
        if len(nz):
            j = nz[0]
            a -= a[:, [j]] * (v * pow(int(v[j]), -1, P) % P)
            a %= P
            k += 1
    return len(a) - k


def check(n):
    columns = profiles(n)
    size, tests = chambers(n, columns)
    a = np.array(list(columns))
    u = np.array(list(columns.values()))
    M = [evaluation(columns, s) for s in [1, -1]]
    hist = Counter()
    bad = []
    for t in tests:
        b = np.all(u <= t, axis=1)
        if b.sum() < 2 or a[b].min(axis=0).any():
            continue
        loss = [deficit(m[b]) for m in M]
        hist[int(b.sum())] += 1
        if any(loss):
            bad.append((11 * n + sum(t), t, loss, a[b].tolist()))
    return {"size": size, "candidates": len(tests), "widths": hist, "loss": bad}


def run():
    return {i: check(i) for i in range(1, 5)}


if __name__ == "__main__":
    emit(run)

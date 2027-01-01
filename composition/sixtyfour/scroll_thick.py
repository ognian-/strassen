"""Actual boundary coefficient ranks and a simultaneous bounded shift search."""

import json
from functools import cache
from itertools import product

import numpy as np

from ..sixtyone.traces import (
    HERE,
    PRIME,
    ROOT,
    dim,
    finite_block,
    scrolls,
    specialize,
    terms,
)
from ..sixtythree.scroll_modes import eliminate
from ._write import emit

B = np.array([np.roll([16, -8, 4, -2, 1], i) for i in range(5)])


def window(d, cost):
    center = (cost - 11 * d) // 5
    width = 17
    bottom = center - 8
    full = np.asarray([u for h in range(3) for u in terms(d - h)])
    y = full[~((full == 0) & (np.roll(full, 2, axis=1) == 0)).any(1)]
    x = np.maximum(-(y @ B) - bottom, 0)
    x = x[(x < width).all(1)]
    arr = np.zeros((width,) * 5, np.int32)
    np.add.at(arr, tuple(x.T), 1)
    for i in range(5):
        np.cumsum(arr, axis=i, out=arr)
    q = np.indices((width,) * 4)
    last = (cost - 11 * d - 5 * bottom) - q.sum(0)
    valid = (last >= 0) & (last < width)
    v = tuple(i[valid] for i in [*q, last])
    counts = arr[v]
    b = counts.argmax()
    return [
        cost,
        d,
        len(counts),
        center,
        tuple(int(a[b]) + bottom for a in v),
        int(counts[b]),
        int(counts[b]) - (10 * (dim(d) + dim(d - 1)) - 35 * d - 803),
    ]


@cache
def block(i, k):
    cut = [{tuple(sorted((j, h))): 1} for j in [i, (i - 2) % 5] for h in range(5)]
    u, ops = finite_block(scrolls(k)[0] + cut, 3)
    v = json.loads((HERE / "scroll_surface.json").read_text())
    marks = json.loads((HERE / "scroll_normal.json").read_text())["families"]
    d = v["sections"][k]["coefficients"]
    scale = (
        specialize(d["C2"])
        * specialize(d["theta3"])
        * pow(specialize(marks[k]["mark"]), -2, PRIME)
        % PRIME
    )
    ops = np.array(ops)
    w = (
        scale * np.tensordot(np.array([specialize(x) for x in v["dual"]]), ops, axes=1)
    ) % PRIME
    return np.array(u), ops, w


def evaluate(d, v, phase):
    full = np.asarray([u for h in range(3) for u in terms(d - h)])
    x = full[(full @ B + np.asarray(v) >= 0).all(1)]
    y = x[((x == 0) & (np.roll(x, 2, axis=1) == 0)).any(1)]
    h = d - y.sum(1)
    g = np.zeros((300, len(y)), dtype=float)
    for k, i in product(range(2), range(5)):
        u, ops, w = block(i, k)
        select = np.flatnonzero((y[:, i] == 0) & (y[:, i - 2] == 0))
        data = np.tile(u, (len(select), 1))
        for j in range(5):
            for r in range(1, d + 1):
                ix = y[select, j] >= r
                if ix.any():
                    data[ix] = data[ix] @ ops[j] % PRIME
        hs = h[select]
        for m, j in enumerate([0, 2, 4, 6, 8]):
            # y_j site phases on tau^(3j), w unchanged, tau^(11k) only w in omitted linear form.
            rot = np.array([pow(ROOT, -3 * 2 * j * 9**a, PRIME) for a in range(5)])
            fac = (
                np.prod(
                    np.array(
                        [
                            [pow(int(q), int(b), PRIME) for b in e]
                            for q, e in zip(rot, y[select].T)
                        ]
                    ),
                    axis=0,
                )
                % PRIME
            )
            a = w * pow(ROOT, 11 * phase[k * 5 + m], PRIME) % PRIME
            off = 6 * (i + 5 * k + 10 * m)
            for s, U in enumerate([a @ a % PRIME, a]):
                z = data * (hs[:, None] == s) - (data @ U) * (hs[:, None] == 2)
                g[off + 3 * s : off + 3 * s + 3, select] = (z * fac[:, None] % PRIME).T
    rank, _ = eliminate(g, len(y))
    return [d, v, len(x), len(y), rank]


def run():
    ph = [0, 2, 2, 0, 1, 0, 0, 1, 2, 2]
    selected = [(17, (34, 35, 34, 34, 34)), (18, (32,) * 5), (18, (31, 31, 34, 31, 34))]
    ranks = [evaluate(d, v, ph) for d, v in selected]
    assert all(a[-1] == a[-2] for a in ranks)
    windows = [window(d, 358) for d in range(16, 21)] + [window(18, 359)]
    assert [a[-1] for a in windows] == [-81, -23, -27, -71, -201, 14]
    return {"ranks": ranks, "windows": windows, "omitted": ph}


if __name__ == "__main__":
    emit(run)

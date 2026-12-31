"""First split of damaged laws on every subset, and on full prefixes of any length."""

import json
from functools import cache

import numpy as np

from ._conceal import price
from .retune import set_up
from .together import masks

REQUIRES = ("hiddenmark", "markedweight", "retune")


@cache
def breaks(h):
    rows = [(m & ~h) & -(m & ~h) for m in masks()]
    assert all(rows)
    S = sorted({t.bit_length() for t in rows})
    full = []
    for r in range(30):
        z = (1 << r) - 1
        bottom, top = 0, 1000
        for m in masks():
            a = m.bit_count() - h.bit_count()
            b = (z & h).bit_count() - (z & m).bit_count() + 1
            if a > 0:
                bottom = max(bottom, -(-b // a))
            elif a < 0:
                top = min(top, b // a)
            elif b > 0:
                top = -1
        if bottom <= top:
            n = 30 * bottom + r
            d = (z & h).bit_count() + bottom * h.bit_count()
            cost = min((z & m).bit_count() + bottom * m.bit_count() for m in masks())
            assert 0 < bottom * 30 + r and d < cost and bottom <= 31
            full.append((n, d, cost))
    return (S[-1], S), min(full) if full else None


def chart(X, L, R, w):
    W = np.tile(w, (9, 1))
    W[range(1, 9), range(8)] = 0
    Y = W @ X.T
    keep = [{}, {}]
    for i in range(9):
        for j in range(9):
            H = (Y[i][L] != Y[j][R]) @ (1 << np.arange(30))
            bad = H >= 0
            for m in masks():
                bad &= (H & m) != m
            if not bad.any():
                continue
            u, ii = np.unique(H[bad], return_index=True)
            for x, row in zip(u, np.flatnonzero(bad)[ii], strict=True):
                for D, data in zip(keep, breaks(int(x)), strict=True):
                    if data is None:
                        continue
                    pair = tuple(sorted((i, j)))
                    test = [data[0], i, j, int(row), int(x), *data[1:]]
                    if pair not in D or test < D[pair]:
                        D[pair] = test

    def changes(D):
        bills = [[0, 1, [list(range(9))]]]
        for n in sorted({w[0] for w in D.values()}):
            bins = price([(i, j, u) for (i, j), u in D.items() if u[0] <= n])
            k = len(bins) if bins else None
            if k != bills[-1][1]:
                bills.append([n, k, bins])
        return {"first": sorted(D.values()), "bills": bills}

    return {"weight": w, "any": changes(keep[0]), "full": changes(keep[1])}


def run(times, inputs):
    def get(n):
        return json.loads((inputs / (n + ".json")).read_text())

    W = (
        [v["weights"] for v in get("hiddenmark")]
        + [get("markedweight")["hidden"]["weights"]]
        + [u["weight"] for u in get("retune")]
    )
    X, L, R = set_up()
    return [chart(X, L, R, w) for w in W]

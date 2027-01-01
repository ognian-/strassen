"""Reorder all gate readings before committing to one of the service leaves."""

from functools import cache

import numpy as np

from ..fiftyfour.smoothcuts import keys
from ..sixtyone import movement_follow as prior
from ._write import emit


def geometry():
    rows = prior.prior.read("stopwork")["readings"]
    K = keys()
    U = np.array(np.unravel_index(K, [len(x) for x in prior.axes()])).T
    assert all(
        list(prior.unrank(int(k))) == list(u)
        for k, u in zip(K[::50], U[::50], strict=True)
    )
    B = np.array(
        [
            np.array([tuple(s) in prior.subsets(t) for t in prior.axes()[axis]])[
                U[:, axis]
            ]
            for axis, s in rows[1:]
        ],
        bool,
    )
    Y = np.where(B[40], np.where(B[15], 0, 1), np.where(B[33], 2, 3))
    assert np.bincount(Y).tolist() == [3807, 5886, 10194, 96933]
    masks = [
        int.from_bytes(np.packbits(v, bitorder="little").tobytes(), "little") for v in B
    ]
    leaves = [
        int.from_bytes(np.packbits(Y == j, bitorder="little").tobytes(), "little")
        for j in range(4)
    ]
    return masks, leaves


def classify(masks, leaves):
    total = sum(leaves)

    def bound(S):
        if any(not (S & ~h) for h in leaves):
            return 0
        return S.bit_count()

    @cache
    def probe(S):
        if not bound(S):
            return 0
        return S.bit_count() + min(bound(S & m) + bound(S & ~m) for m in masks)

    vals = [total.bit_count() + probe(total & m) + probe(total & ~m) for m in masks]
    return sorted((v, i + 1) for i, v in enumerate(vals))


def run():
    M, L = geometry()
    J = L[1]
    T = [L[0], J & ~M[25], J & M[25], *L[2:]]
    fixed = classify(M, L)
    ordered = classify(M, T)
    total = sum(L)
    cost = 2 * total.bit_count()

    # Ignore all local work for every question splitting the second leaf.
    def lower(S):
        H = (S & ~J).bit_count()
        t = (S & J).bit_count()
        if not H or not t:
            return 0 if any(not (S & ~u) for u in L) else H
        return H + min(H, t)

    def fee(S, m):
        j = S & J
        return (S & ~J).bit_count() if j & m and j & ~m else S.bit_count()

    @cache
    def step(S):
        if not lower(S):
            return 0
        return min(fee(S, m) + lower(S & m) + lower(S & ~m) for m in M)

    rivals = []
    for bound, j in fixed:
        plain = bound - 3 * J.bit_count()
        if plain > cost:
            continue
        r = M[j - 1]
        vals = []
        for S in (total & r, total & ~r):
            if not lower(S):
                vals.append([0, 0])
                continue
            best = min(
                (fee(S, m) + step(S & m) + step(S & ~m), i + 1) for i, m in enumerate(M)
            )
            vals.append(list(best))
        rivals.append(
            [j, fee(total, r), *vals, fee(total, r) + sum(u[0] for u in vals)]
        )
    a = prior.prior.read("movement_leaf", 61)
    old = prior.prior.read("movement_threshold", 62)
    assert old["price_upper"] == "145/218"
    assert a["best"][0][1] == 26 and a["best"][0][0][1:3] == [9, 11]
    return {
        "rivals": rivals,
        "first": fixed,
        "extra": ordered,
        "constant": [j + 1 for j, m in enumerate(M) if not m & J or not J & ~m],
        "fixed_price": a["fixed"][0],
        "editable": a["best"][0],
        "threshold": old["price_upper"],
        "leaves": [m.bit_count() for m in T],
    }


if __name__ == "__main__":
    emit(run)

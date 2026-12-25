"""Exact price of simultaneous robustness under three tree operations."""

import json
from collections import Counter
from itertools import combinations
from pathlib import Path

import numpy as np

from ._topology import BANK, FOREST, LEAVES, exchange
from .topology import direct, nni, regraft


def swaps(T):
    for a, b in combinations(LEAVES, 2):
        yield (a, b), frozenset(exchange(t, a, b) for t in T)


def certify(dual):
    # The rooted triple ab|c is true iff a,b have more common ancestors
    # than a,c. This calculation is independent of the clade reader.
    A, B, C = np.array(
        [
            (i, j, k)
            for i, j in combinations(range(len(LEAVES)), 2)
            for k in range(len(LEAVES))
            if k not in (i, j) and (LEAVES[i], LEAVES[j], LEAVES[k]) not in BANK
        ],
        dtype=np.int16,
    ).T

    def view(T):
        Z = np.array([[bool(w & a) for w in T] for a in LEAVES], dtype=np.int16)
        G = Z @ Z.T
        return G[A, B] > G[A, C]

    triple = np.zeros(len(A), dtype=np.int32)
    prices = Counter()
    target = 0
    for (k, i, e, j, deficit), w in dual:
        assert w > 0
        T = next(U for t, U in (swaps, nni, regraft)[k](FOREST[i]) if list(t) == e)
        assert T not in FOREST and i != j
        R = FOREST[j]
        assert deficit == 3 - (direct(T, BANK) ^ direct(R, BANK)).bit_count()
        target += w * deficit
        for v in T ^ R:
            if v not in BANK:
                prices[v] += w
        triple += w * (view(T) ^ view(R))
    return [target, max(prices.values()), int(triple.max())]


def run(times, inputs):
    z = json.loads(Path(__file__).with_name("_treejoint.json").read_text())
    P = json.loads(Path(__file__).with_name("_treefit.json").read_text())["repair"]
    weights = certify(z["dual"])
    assert weights == [37, 6, 6]
    joint = [tuple(q) if isinstance(q, list) else q for q in z["bank"]]
    sequential = [tuple(q) for q in P] + z["append"]
    assert len(set(BANK + joint)) == 33 and len(set(BANK + sequential)) == 34
    fused = list(dict.fromkeys(BANK + sequential + joint))
    masks = [
        sum(1 << fused.index(t) for t in BANK + G)
        for G in (sequential[:6], sequential, joint)
    ]
    fixed = [direct(T, fused) for T in FOREST]
    out = []
    for f in (swaps, nni, regraft):
        counts = Counter()
        skipped = 0
        for i, T in enumerate(FOREST):
            for e, H in f(T):
                if H in FOREST:
                    skipped += 1
                    continue
                L = fixed[:]
                L[i] = direct(H, fused)
                delta = [a ^ b for a, b in combinations(L, 2)]
                result = tuple(min((v & m).bit_count() for v in delta) for m in masks)
                assert min(result[1:]) >= 3
                counts[result] += 1
        out.append([f.__name__, skipped, sorted(counts.items())])
    return {"certificate": z, "prices": weights, "edits": out}

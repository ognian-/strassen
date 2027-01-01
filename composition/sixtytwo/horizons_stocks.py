"""Simultaneous field protection, sliced Walsh support and named edit receipts."""

from collections import Counter, defaultdict
from itertools import combinations, permutations, product

import numpy as np

from ..sixtyone import horizons_hodge as H
from ..sixtyone import horizons_stocks as S
from ._write import emit


def cover(h, stock):
    U, I = S.receiver(h)
    n = len(I)
    installed = I + stock["entrants"] + stock["chosen"]
    B = U[installed].astype(np.int16)
    M = S.relations(B, n, 2)
    assert np.array_equal(M[:, n:], np.eye(len(M)))
    keys = S.keys(M, 2)
    a, b = np.triu_indices(len(B), 1)
    groups = defaultdict(list)
    ids = np.argsort(keys)
    equal = np.flatnonzero(np.diff(keys[ids]) == 0)
    for i in np.union1d(equal, equal + 1):
        j = ids[i] - 1
        g = (
            []
            if j < 0
            else [int(j)]
            if j < len(B)
            else [int(a[j - len(B)]), int(b[j - len(B)])]
        )
        groups[int(keys[ids[i]])].append(set(g))
    hits = sorted(
        {tuple(sorted(x ^ y)) for g in groups.values() for x, y in combinations(g, 2)}
    )
    J = sorted(set(range(len(U))) - set(installed))
    T = S.om.exact(U[J], S.om.inverse(U[I], bits=2)) & 1
    assert np.array_equal((T @ B[:n]) % 2, U[J] % 2)
    cuts = np.array([T[:, [x for x in g if x < n]].sum(1) % 2 for g in hits])
    need = np.array([5 - len(g) for g in hits])
    cats = defaultdict(list)
    for j, c in zip(J, cuts.T, strict=True):
        cats[tuple(map(int, c))].append(j)
    layers = [{tuple(need): []}]
    while any(layers[-1]) and tuple(0 * need) not in layers[-1]:
        nxt = {}
        for state, path in layers[-1].items():
            for key, ids in cats.items():
                rest = tuple(np.maximum(np.array(state) - key, 0))
                candidate = next((x for x in ids if x not in path), None)
                if rest != state and candidate is not None:
                    nxt.setdefault(rest, [*path, candidate])
        layers.append(nxt)
    extra = layers[-1][tuple(0 * need)]
    assert len(extra) <= 2 or all(v == 1 for v in need)
    T = U[installed + extra].astype(np.int16)
    cases = [S.scan(S.relations(T, n, p), p) for p in (2, 3)]
    assert all(t["minimum"] for t in cases)
    return {
        "n": n,
        "old": len(B),
        "ties": hits,
        "spares": len(J),
        "cuts": len(cats),
        "layers": [len(x) for x in layers],
        "single": sum(len(v) for c, v in cats.items() if np.all(np.array(c) >= need)),
        "extra": extra,
        "results": cases,
    }


def cube():
    def row(q, h):
        return [v for v in range(1 << q) if v not in (0, h)]

    partial = []
    for q in (3, 4):
        for h in range(1, 1 << q):
            v = H.saturation(H.matrix(q, [row(q, h)]))
            assert v == 1 + (q == 3)
            partial.append([q, h, v])
    pair = []
    for i, j in product(range(1, 8), repeat=2):
        v = H.saturation(H.matrix(3, [row(3, i), row(3, j)]))
        assert v == 1
        pair.append(v)
    # Fully pinned by rows 3,5,6,7. Restrict two independent exceptional rows.
    table = H.frames()["tables"]
    blocks = defaultdict(set)
    receipts = defaultdict(set)
    for a, b, c in permutations(range(1, 8), 3):
        if a ^ b == c:
            continue
        T = (0, a, b, a ^ b, c, a ^ c, b ^ c, a ^ b ^ c)
        u = T.index(7)
        signs = tuple(H.octonion(T[i], T[j])[0] for i, j in product(range(8), repeat=2))
        words = tuple(tuple((k >> x & 1, k >> (x + 8) & 1) for k in table) for x in T)
        assert tuple(v[0][1] for v in words) == tuple(int(i == u) for i in range(8))
        # Query zero and second missing word on a pinned row, allowing zero
        # on just the distinguished request. This is a new extension menu.
        prices = tuple(1 + int(i != u) for i in range(1, 8))
        blocks[signs].add(prices)
        receipts[signs, prices].add(words)
    return {
        "deletions": partial,
        "paired": Counter(pair),
        "signs": [len(blocks), sorted(set(map(len, blocks.values())))],
        "combined": [len(receipts), sorted(set(map(len, receipts.values())))],
    }


def run():
    return {
        "stocks": [
            cover(h, p)
            for h, p in enumerate(S.old(60, "horizons")["integral"]["stocks"], 6)
        ],
        "cube": cube(),
    }


if __name__ == "__main__":
    emit(run)

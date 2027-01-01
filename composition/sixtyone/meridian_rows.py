"""Partial stabilizers of a rational Fermat character. Independent term-level ledgers."""

from collections import Counter, defaultdict
from itertools import combinations
from math import comb

import numpy as np

from .horizons import emit
from .meridian_higher import V, words

P = {t: int(t % 11 in {1, 3, 4, 5, 9}) for t in V}
TRIPLE = ((0, 0, 3, 21, 9, 0), (3, 15, 12, 0, 3, 0), (21, 6, 0, 6, 0, 0))


def gaps(q):
    return Counter(
        sum(max(0, x - y) for x, y in zip(v, w))
        for (t, v), (s, w) in combinations(V.items(), 2)
        if (t - s) % q == 0
    )


def layers(k):
    """First five slots total k, sixth 0..10. C3 preserves last entry.
    For each t subgroup the first four values determine the fifth by degree.
    """
    b = np.array(list(words(k)), np.int16)
    digits = np.array([32**i for i in range(4)], np.int64)
    assert len(b) == comb(k + 4, 4)
    piles = []
    for t, v in V.items():
        z = b + np.array(v[:5], np.int16)
        keep = np.flatnonzero(z.max(axis=1) <= 32)
        key = (z[keep, :4] - 1) @ digits + (t % 3) * 32**4
        piles.append((keep, np.full(len(keep), t, np.int16), key))
    i, t, y = [np.concatenate(x) for x in zip(*piles)]
    del piles
    live = np.bincount(i, minlength=len(b)) != 0
    free = b[~live].tolist()
    history = []
    while len(i):
        _, r, w = np.unique(y, return_inverse=True, return_counts=True)
        single = w[r] == 1
        history.append([int(live.sum()), len(i), len(w), int(single.sum())])
        if not single.any():
            break
        live[i[single]] = False
        keep = live[i]
        i, t, y = i[keep], t[keep], y[keep]
    rows = defaultdict(list)
    for row, idx, tt in zip(y.tolist(), i.tolist(), t.tolist()):
        rows[row].append((idx, tt))
    pending = set(np.flatnonzero(live).tolist())
    clusters = []
    while pending:
        cluster = {min(pending)}
        while True:
            hits = [r for r in rows.values() if any(idx in cluster for idx, _ in r)]
            bigger = {idx for r in hits for idx, _ in r}
            if bigger == cluster:
                break
            cluster = bigger
        pending -= cluster
        labels = sorted(cluster)
        mat = sorted(
            tuple(sorted((labels.index(idx), tt) for idx, tt in r)) for r in hits
        )
        clusters.append((tuple((*b[idx].tolist(), 0) for idx in labels), mat))
    return free, history, clusters


def turn(b, r):
    return b[r:5] + b[:r] + b[5:]


def direct(columns):
    data = defaultdict(list)
    for i, b in enumerate(columns):
        for t, v in V.items():
            z = tuple(x + y for x, y in zip(v, b))
            if max(z) <= 32:
                data[(z, t % 3)].append((i, t))
    return sorted(tuple(r) for r in data.values())


def audit(k):
    free, log, clusters = layers(k)
    pairs = []
    triples = []
    for columns, mat in clusters:
        assert direct(columns) == mat
        if len(columns) == 2:
            labels = [(a, b) for ((_, a), (_, b)) in mat]
            costs = sorted({P[a] - P[b] for a, b in labels})
            assert len(costs) >= 2
            pairs.append([columns, labels, costs])
        else:
            assert len(columns) == 3
            rotations = [
                i for i in range(5) if set(columns) == {turn(b, i) for b in TRIPLE}
            ]
            (r,) = rotations
            rotated = [turn(b, r) for b in TRIPLE]
            adj = pow(16, -r, 33)
            labels = sorted(
                tuple(
                    sorted((rotated.index(columns[i]), adj * t % 33) for i, t in line)
                )
                for line in mat
            )
            ref = [((0, 4), (1, 16)), ((0, 17), (1, 29), (2, 2)), ((1, 1), (2, 7))]
            assert labels == ref
            # A complex, non-Betti control for this single residual triple.
            c = {t: 1 + (t == 29) for t in V}
            assert all(sum(c[t] * (-1) ** i for i, t in line) == 0 for line in ref)
            triples.append(r)
    return {
        "first_five_degree": k,
        "termwise_count": len(free),
        "rounds_columns_entries_rows_singles": log,
        "pairs_columns_labels_costs": pairs,
        "triple_rotations": sorted(triples),
        "counts": [len(pairs), len(triples)],
    }


def run():
    """Rank obstruction between a single rational input and a whole character orbit."""
    profiles = []
    for q in (3, 11, 33):
        blocks = defaultdict(list)
        for t in V:
            blocks[(19 * t) % q].append(t)
        profiles.append([q, sorted(blocks.items()), sorted(gaps(q).items())])
    assert [len(row[1]) for row in profiles] == [2, 10, 20]
    assert gaps(11) == {44: 10} and min(gaps(3)) > 22
    check = [audit(k) for k in range(30, 34)]
    assert check[0]["counts"] == [0, 0]
    assert [c["termwise_count"] for c in check] == [0, 0, 15, 80]
    assert check[-1]["triple_rotations"] == list(range(5))
    return {
        "order_characters_half_L1": profiles,
        "C3_first_five_small_last": check,
        "triple": TRIPLE,
        "triple_rows": direct(TRIPLE),
        "square_mod11": sorted(t for t, p in P.items() if p),
    }


if __name__ == "__main__":
    emit(run)

"""Parity, current actions and all common insertion suffixes."""

from collections import Counter
from itertools import combinations
from math import comb

import numpy as np

from ._editables import historical

N = 1 << 14
tail = 3 << 12


def walsh(X):
    for i in range(len(X).bit_length() - 1):
        m = X.reshape(-1, 2, 1 << i, *X.shape[1:])
        v = m[:, 0].copy()
        m[:, 0] += m[:, 1]
        m[:, 1] = v - m[:, 1]
    return X


def safe(t):
    # f and g are the events that the first and second action are forced.
    a = walsh((t == 1).astype(np.int64))
    b = walsh((t == 2).astype(np.int64))
    counts = walsh((a * b).sum(axis=1))
    assert counts.min() >= 0 and not (counts % len(t)).any()
    return set(np.flatnonzero(counts == 0).tolist())


def invisible(permitted):
    # With F(0) and F(1), allowed kernel vectors must have zero
    # low digit and even weight. Its tail-parity projection is injective.
    D = {i for i in permitted if i and i % 2 == 0 and i.bit_count() % 2 == 0}
    assert all((i & tail).bit_count() == 1 for i in D)
    B = [sum((comb(j, k) % 2) << k for k in range(j + 1)) for j in range(14)]
    pairs = [
        [i, j, B[i] ^ B[j]]
        for i, j in combinations(range(1, 14), 2)
        if B[i] ^ B[j] in D
    ]
    prefix = next(k for k in range(11, 13) if k == 12 or B[12] ^ B[13] in D)
    return [len(D), 14 - int(bool(D)), 12 - int(bool(pairs)), prefix, pairs]


def rules(i):
    t = historical(i)["ties"][:, :, 0, :].reshape(-1, 24)
    D = safe(t)
    extra = (D - {0}) & set(range(4096))
    assert extra in (set(), {16, 128})
    lane = {i for i in range(N) if (i & tail).bit_count() == 1} if len(D) > 1 else set()
    assert D == {0} | lane | extra
    for j in (12, 13) if lane else ():
        # If differing in one tail bit, inserting it forces the common
        # value to one. Within this slice all other outside directions fail.
        S = safe(t[np.arange(N) & (1 << j) != 0])
        assert {k for k in S if k < 4096} == {0} | extra
    remaining = {i for i in D if i & 4095 in {0} | extra}
    # This down-set is safe after insertions or clears.
    assert all((d & ~(1 << j)) in remaining for d in remaining for j in range(14))
    counts = []
    for allowed in (D, remaining):
        price = invisible(allowed)
        counts.append([len(allowed), *price])
    return [i, sorted(extra), sorted(remaining), counts], t


def singles():
    # The only candidate one-row improvements, on reversed addresses.
    ms = np.arange(N)
    p = np.array([int(f"{k:014b}"[::-1], 2) for k in ms])
    raw = [
        ms & 1,
        np.array([i.bit_count() for i in range(N)]),
        np.array([(i & 0x5555).bit_count() for i in range(N)]),
    ]
    H = np.array([[comb(i, j) for j in range(14)] for i in range(14)])
    V = ((ms[:, None] >> np.arange(14)) & 1) @ H
    for j in range(1, 14):
        groups = np.unique(
            np.stack([*raw, V[:, j]], axis=1), axis=0, return_inverse=True
        )[1]
        yield j, groups[p].reshape(-1)


def pricing(i, t, features):
    b = 1 << np.arange(24)
    a, c = (t == 1) @ b, (t == 2) @ b
    answers = []
    for j, f in features:
        hits = []
        for u in [0, *[1 << b for b in range(14)]]:
            x = np.arange(N) | u
            g, h = np.zeros(N, dtype=np.int64), np.zeros(N, dtype=np.int64)
            np.bitwise_or.at(g, f, a[x])
            np.bitwise_or.at(h, f, c[x])
            if ((g & h) != 0).any():
                if not u:
                    break
                g0 = np.flatnonzero(g & h)[0]
                mask = int(g[g0] & h[g0])
                q = (mask & -mask).bit_length() - 1
                pair = [
                    int(np.flatnonzero((f == g0) & ((v[x] >> q) & 1))[0])
                    for v in (a, c)
                ]
                assert t[pair[0] | u, q] == 1 and t[pair[1] | u, q] == 2
                hits.append([u, *pair, q // 2, q % 2 + 2])
        else:
            assert hits
            answers.append([i, j, len(hits), hits[0]])
    return answers


def run(times, inputs):
    log = []
    trials = []
    features = list(singles())
    for i in range(24):
        r, t = rules(i)
        log.append(r)
        trials.extend(pricing(i, t, features))
    assert len(trials) == 6 and {t[0] for t in trials} == {1, 5, 8, 14}
    return {
        "types": sorted(Counter(x[3][0][0] for x in log).items()),
        "log": log,
        "single": trials,
    }

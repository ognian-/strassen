"""Removing an installed address from the weighted 30-clock."""

from collections import Counter
from itertools import combinations

from ..fiftyeight.weightname import E, U, differences, mul, population
from ..fortyseven.common import past


def read(v, w):
    r = E
    for a, b in zip(v, w, strict=True):
        for _ in range(b):
            r = mul(r, a)
    return r


def prefix(M, t):
    return min((t // 30) * v.bit_count() + (v % (1 << (t % 30))).bit_count() for v in M)


def score(p, w, orig):
    records = {}
    trace = None
    for v, z in p.items():
        key = read(v, w)
        if key in records:
            trace = trace or [records[key], z]
        records[key] = z
    M = differences(w)
    assert 0 not in M
    T = sorted(M, key=lambda j: (j.bit_count(), j))
    assert all(any(v & d == v for v in T) for d in orig)
    ts = []
    for h in range(1, 20):
        t = ts[-1] if ts else 1
        while prefix(T, t) < h:
            t += 1
        ts.append(t)
    return {
        "size": len(records),
        "tie": trace,
        "sum": sum(w),
        "equal": orig == T,
        "masks": [[k, list(M[k])] for k in T],
        "distance": T[0].bit_count(),
        "times": ts,
    }


def run(times=None, inputs=None):
    points = population()
    orig = past(58, "lastbit")["masks"]
    distances = Counter(
        sum(x != y for x, y in zip(v, u, strict=True))
        for v, u in combinations(points, 2)
    )
    boards = []
    for w in ([1, 1, 1, 1, 9, 3, 4, 1], [0, 0, 1, 2, 4, 10, 0, 0]):
        keep = []
        for i in range(-1, 8):
            v = list(w)
            if i >= 0:
                v[i] = 0
            keep.append([None if i < 0 else U[i], score(points, v, orig)])
        boards.append({"weights": w, "marks": keep})
    return {
        "vectors": len(points),
        "distances": sorted(distances.items()),
        "boards": boards,
    }

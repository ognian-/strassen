"""Dyad parity after a short scalar triple on board 26."""

from collections import Counter
from itertools import combinations

from ._write import emit
from .pivotclass import excluded
from .pivotodd import inputs, past


def solve(C, I, y, three, S, tags):
    # The first diagonal is fixed on three, using the GL(2) action.
    # Other diagonal added to it, and both off-diagonals, lie in the same binary kernel.
    keys = {0: 0}
    H = [0]
    for j, k in enumerate(S):
        x = tags[k]
        m = 1 << j
        while x and x.bit_length() in keys:
            t, w = keys[x.bit_length()]
            x, m = x ^ t, m ^ w
        if x:
            keys[x.bit_length()] = x, m
        else:
            H += [a ^ m for a in H]
    values = {a & b for a in H for b in H}
    if not any((7 & ~k) in values for k in H):
        return 0
    if excluded(C, I, y, three, S):
        return 1
    zero = [0] * len(y)
    H = [
        k
        for k in H
        if not k
        or not excluded(C, I, zero, [x for i, x in enumerate(S) if k >> i & 1], S)
    ]
    values = {a & b for a in H for b in H}
    if not any((7 & ~k) in values for k in H):
        return 2
    return H


def run():
    n, _H, _rows, _cols, C, I, y, avail = next(q for q in inputs() if q[0] == 26)
    _, (_, d, _w, tags), _ = past(64, "pivotodd")[n]
    assert d == 3
    T = dict(zip(avail, tags))
    U = past(64, "pivotclass")
    raw = C.tolist()
    y = y.tolist()
    seen = set()
    counts = Counter()
    keep = []
    for three, num, blocks in U:
        for B in blocks:
            for J in combinations(B, min(len(B), 4)):
                key = tuple(three), tuple(sorted(J))
                if key in seen:
                    continue
                seen.add(key)
                S = three + list(J)
                h = solve(raw, I, y, three, S, T)
                if isinstance(h, int):
                    counts[h] += 1
                else:
                    keep.append([S, h])
    print(counts, len(keep), keep[:3], flush=True)
    return [[counts[i] for i in range(3)], keep]


if __name__ == "__main__":
    emit(run)

"""Degree 34 on the entire marked orbit, including the free-coordinate tail."""

from collections import Counter
from itertools import combinations
from math import comb

import numpy as np

from ..sixtyone.orbit import V, turn
from ..sixtyone.traces import terms
from ._write import emit


def survivors(d, z):
    cuts = np.array(list(combinations(range(1, d + 5), 4)), dtype=np.int16)
    a = np.diff(cuts, axis=1, prepend=0, append=d + 5) - 1
    assert len(a) == comb(d + 4, 4)
    for v in V.values():
        if v[5] + z <= 32:
            a = a[(a + np.array(v[:5]) >= 33).any(axis=1)]
    return {(*x, z) for x in map(tuple, a.tolist())}


def pack(x):
    return sum(t << (8 * j) for j, t in enumerate(x))


def slots(x):
    return tuple((x >> (8 * j)) & 255 for j in range(6))


def isolate(active, fixed=False):
    arr = [pack(x) for x in active]
    pairs = Counter(i + j for i in arr for j in arr)
    marks = pack([128] * 6)
    shifts = [
        pack([32 - x + 33 * (i == j) for i, x in enumerate(v)])
        for v in V.values()
        for j in range(6)
    ]

    def possible(y):
        if y in pairs:
            return True
        if y >> 40 < 22:
            return False
        if y >> 40 >= 44:
            return True
        return any(not ((y - z - (22 << 40)) & marks) for z in arr)

    out = []
    for b in sorted(active):
        if b != min(turn(b, j) for j in range(5)):
            continue
        sq = 2 * pack(b)
        if pairs[sq] != 1:
            continue
        for i, t in enumerate(shifts):
            h = t - sq
            if h & marks:
                continue
            others = shifts[i // 6 * 6 : i // 6 * 6 + 6] if fixed else shifts
            if not any(
                possible(e - h) for e in others if e != t and not ((e - h) & marks)
            ):
                out.append([b, slots(h)])
                break
    return out


def witness(b, i, n):
    for t, v in V.items():
        if all(
            n * x + w < (33 * n if j == i else 33)
            for j, (x, w) in enumerate(zip(b, v, strict=True))
        ):
            return t
    return None


def tail(active):
    fixed = isolate(active, True)
    remaining = active.difference(turn(b, r) for b, _ in fixed for r in range(5))
    assert len(remaining) == 100 and all(max(x) >= 31 and x[5] <= 1 for x in remaining)
    layers = []
    for r in range(22, 33):
        n = (11 + 33 - r) // (33 - r)
        tests = Counter(witness((*b, r), 5, n) for b in terms(34 - r))
        assert None not in tests and n * (34 - r) < 33
        layers.append([r, n, sorted(tests.items())])
    groups = []
    for b in sorted(remaining):
        r = b[4]
        if r not in (31, 32):
            continue
        w = next(([n, t] for n in range(2, 7) if (t := witness(b, 4, n))), None)
        if not w:
            assert b == (0, 0, 0, 2, 32, 0)
        groups.append([b, w])
    v = (16, 25, 4, 31, 1, 22)
    e = (0, 0, 6, 100, 64, 0)
    assert v in V.values()
    h = [32 + 33 * j - x - y for x, y, j in zip(v, e, (0, 0, 0, 3, 1, 0), strict=True)]
    assert sum(h) == 55 and min(h) >= 0
    return {"fixed": fixed, "layers": layers, "axis": groups, "mixed": [v, e, h]}


def run():
    a = set()
    for start in (0, 11):
        for z in range(start, start + 11):
            s = survivors(34 - z, z)
            if not s:
                break
            a.update(s)
    rounds = []
    while True:
        t = isolate(a)
        if not t:
            break
        rounds.append(t)
        a.difference_update(turn(b, r) for b, _ in t for r in range(5))
    return {
        "rounds": rounds,
        "left": sorted({min(turn(x, r) for r in range(5)) for x in a}),
        "tail": tail(a),
    }


if __name__ == "__main__":
    emit(run)

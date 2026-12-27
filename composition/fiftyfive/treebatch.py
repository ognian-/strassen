"""Laminar prefix tests growing above either of the two small five-batch examples."""

from collections import Counter
from itertools import combinations

from ..fiftyfour.hitdepth import plain
from ..fiftyfour.rounds import reader
from ..fiftythree.overlaps import depth
from ..fortyseven.common import past


def required(h):
    for r in range(1, 2 * h + 8):
        q, s = divmod(2 * h + 1, r)
        if (q + 1) ** (r - s) * (q + 2) ** s >= 1 << h:
            return r
    raise AssertionError


def product(h, suffix):
    W = [i for i in range(16) if suffix >> i & 1]
    words = [(u, v) for u in range(1 << h) for v in W]
    digits = [
        tuple(
            int((u >> (h - i)) == w)
            for i in range(1, h + 1)
            for w in range(1, 1 << i, 2)
        )
        + tuple(v >> j & 1 for j in range(4))
        for u, v in words
    ]
    assert len(set(digits)) == len(words)
    P = [sum(x << j for j, x in enumerate(z)) for z in zip(*digits)]
    H = (1 << len(words)) - 1
    E = [1 << i | 1 << j for i, j in combinations(range(len(words)), 2)]
    return H, P, E


def run(times, inputs):
    logs = []
    calibration = past(54, "rounds")
    assert len(calibration["edits"]) == 192
    for suffix in (6650, 7164):
        for h in (0, 1):
            H, P, E = product(h, suffix)
            q = plain(P, E)(H)
            values, d, fixed = depth(H, P, E)
            assert q == h + 4 and max(values) == 2 * h + 6 and d == 2 * h + 7
            t, v, _ = reader(P, E)(H, d)
            assert t >= 5
            logs.append([suffix, h, H.bit_count(), q, max(values), d, t, v, fixed])
    for h in range(1, 7):
        H, P, E = product(h, 6650)
        # One copy of the suffix suffices for the laminar condition.
        n = (6650).bit_count()
        B = [sum(1 << i for i in range(1 << h) if p >> (n * i) & 1) for p in P[:-4]]
        assert all(not x & y or (x & y) in (x, y) for x, y in combinations(B, 2))
        assert sum(not p & 1 for p in B) == len(B)
    checks = [*range(1, 50), 100, 250, 500, 1000, 10000]
    return {
        "extension": logs,
        "lower": [[h, required(h)] for h in checks],
        "banks": sorted(Counter(x[5] for x in calibration["edits"]).items()),
    }

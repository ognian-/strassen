"""Independent enumeration of the physical and information trade-offs of the Jones charts."""

import json
from collections import Counter
from functools import cache
from pathlib import Path

import numpy as np

from ._boxes import ALL
from ._chart import nodes


@cache
def trees(s):
    if s.bit_count() == 1:
        return (s,)
    return tuple(
        (a, b)
        for i in range(1, s)
        if i & s == i and i & (s & -s)
        for a in trees(i)
        for b in trees(s - i)
    )


def run(times, inputs):
    panel = json.loads((Path(inputs) / "exteriors.json").read_text())
    bank = trees(ALL)
    assert len(bank) == 10395
    r = np.array([nodes(t)[:-1] for t in bank], dtype=np.int16) - 1
    assert r.shape == (10395, 12)
    W = np.array([[(t - 1).bit_length() for t in v[2]] for v in panel["common_cuts"]])
    prices = np.max(W[r], axis=1)
    for j, (best, total, _) in enumerate(panel["optimum"]):
        assert (
            min(prices[:, j]) == best
            and np.count_nonzero(prices[:, j] == best) == total
        )
    pop = []
    for name, _, C, _, (bill, count, _), picks in panel["programs"]:
        width = np.array([row[4] for row in C], dtype=int)
        raw = np.max(width[r], axis=1)
        assert np.min(raw) == bill and np.count_nonzero(raw == bill) == count
        joint = []
        for j in (6, 7, 8):
            frontier = []
            low = max(width) + 1
            for b in sorted(set(prices[:, j].tolist())):
                use = prices[:, j] <= b
                h = int(np.min(raw[use]))
                if h >= low:
                    continue
                low = h
                rows = np.flatnonzero(use & (raw == h))
                frontier.append([b, h, len(rows), bank[int(rows[0])]])
            joint.append(frontier)
        # require a safe update from the unaugmented crossing values, then add a u derivative or the named auxiliaries.
        safe = []
        for j in range(3):
            h = np.array([panel["profiles"][row[7 + j]][2][2] is None for row in C])
            ok = np.all(h[r], axis=1)
            extra = np.array([row[(4, 6, 5)[j]] for row in C])
            value = np.max(extra[r], axis=1)
            if np.any(ok):
                b = int(np.min(value[ok]))
                rows = np.flatnonzero(ok & (value == b))
                safe.append([int(np.sum(ok)), b, len(rows), bank[int(rows[0])]])
            else:
                safe.append([0])
        full = Counter(tuple(map(int, z)) for z in zip(raw, prices[:, 6], strict=True))
        pop.append([name, joint, safe, sorted([*t, k] for t, k in full.items())])
    return {
        "drawings": len(bank),
        "comparison": ["mask", "sign", "signed"],
        "charts": pop,
    }

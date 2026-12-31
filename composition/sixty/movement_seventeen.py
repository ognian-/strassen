"""Three changes and four lies. Delay every adaptive decision until date fifteen."""

import argparse
import json
from collections import Counter
from itertools import combinations, pairwise, product
from pathlib import Path

from ..fiftyseven.movement import read
from .movement_clashes import ratios
from .movement_fifteen import W, allrows, prefix_states
from .movement_phase import DIRS, RIVALS, area, quartet

MENU = (
    (11, 2, 0),
    (13, 9, 8),
    (7, 11, 2),
    (6, 3, 9),
    (6, 9, 13),
    (2, 11, 7),
    (2, 11, 3),
    (2, 2, 11),
)
FIRST = W + MENU[0]
TAILS = ((0, 1), (3, 4))


def overlaps(C):
    hist = Counter()
    for j in range(6):
        X = [C[x][j] for x in FIRST]
        intervals = [(u, v) for u, v in combinations(range(17), 2) if X[u] == X[v]]
        assert all(v - u >= 3 for u, v in intervals)
        for (u, v), (x, y) in combinations(intervals, 2):
            cost = v - u - 1 + y - x - 1
            if v > x or cost > 8:
                continue
            assert cost >= 6
            assert not any(t >= y and cost + r - t - 1 <= 8 for t, r in intervals)
            hist[j, cost] += 1
    return [[j, cost, n] for (j, cost), n in sorted(hist.items())]


def joint_resources(Y, Q, word):
    # A bit for every prefix for which this pair can end with ratio h/g,
    # reserving at least s changes and at least e total lies for the suffix.
    H = prefix_states(Y, Q, 3, word)
    for j, (a, b) in enumerate(RIVALS):
        for s in range(4):
            for e in range(4 - s):
                R = [0] * 13
                for ds in range(s + 1):
                    for de in range(e + 1):
                        A = H[a][3 - ds][4 - de]
                        B = H[b][3 - s + ds][4 - e + de]
                        for g, x in enumerate(A, 1):
                            if not x:
                                continue
                            inv = pow(g, -1, 13)
                            for h, y in enumerate(B, 1):
                                if v := x & y:
                                    R[h * inv % 13] |= v
                if any(R):
                    assert s + e <= 2
                    yield j, s, e, [(v, x) for v, x in enumerate(R) if x]


def blocked(schedule, H, C):
    # For an initial ratio v, keep some readings. An omitted one can always
    # be explained by spending one of the pooled lies. Changes are pooled
    # only after the actual prefix expenditures have been checked.
    out = 0
    for j, s, e, R in H:
        w = [C[q][j] for q in schedule]
        length = max(0, len(w) - e)
        for y in combinations(w, length):
            cost = sum(a != b for a, b in pairwise(y))
            if cost > s:
                continue
            for v, rows in R:
                if cost < s or not y or v == y[0]:
                    out |= rows
    return out


def pool(Q, C):
    hist = overlaps(C)
    stats = Counter()
    Y = sorted(set(allrows(C, Q, stats, FIRST, 3)))
    H = list(joint_resources(Y, Q, W))
    remaining = (1 << len(Y)) - 1
    actions = []
    for q in MENU:
        lose = blocked(q, H, C)
        remaining &= lose
        actions.append([q, lose.bit_count(), remaining.bit_count()])
    assert actions[0][-1] == len(Y) == 138160
    assert remaining.bit_count() == 36
    return {
        "word": FIRST,
        "overlap": hist,
        "tallies": [[k, j, v] for (k, j), v in sorted(stats.items())],
        "normalized": len(Y),
        "attempts": actions,
        "unresolved": [Y[i] for i in indices(remaining)],
    }


def indices(x):
    while x:
        k = x & -x
        yield k.bit_length() - 1
        x ^= k


def last(Y, Q, C):
    H = list(joint_resources(Y, Q, W))
    full = (1 << len(Y)) - 1
    count = 0
    for q in product(range(14), repeat=3):
        assert blocked(q, H, C) == full
        count += 1
    extended = [(*w, v) for w in Y for v in range(1, 13)]
    T = list(joint_resources(extended, Q, W + (2,)))
    u, v = [blocked(q, T, C) for q in TAILS]
    assert not u & v
    return {
        "triples": count,
        "prefixes": len(Y),
        "first": 2,
        "tails": TAILS,
        "risks": [u.bit_count(), v.bit_count()],
        "change_on": [[j // 12, j % 12 + 1] for j in indices(u)],
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--stage", choices=["pool", "last"], required=True)
    opt = p.parse_args()
    M = quartet()
    Q = [[area(m, p, 13) for m in M] for p in DIRS]
    C = ratios()
    if opt.stage == "pool":
        r = pool(Q, C)
    else:
        r = last(read("movement_seventeen_pool", 60)["unresolved"], Q, C)
    opt.out.write_text(json.dumps(r, indent=2) + "\n")

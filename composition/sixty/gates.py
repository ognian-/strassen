"""Exact purchase costs on every signed edge of the tesseract."""

import argparse
import json
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path

EDGES = [(x, x | (1 << i)) for x in range(16) for i in range(4) if not (x >> i & 1)]
H = [(i, j) for i, j in EDGES if j < 8]
F = [
    [q for q, (i, j) in enumerate(H) if i & m == j & m == s]
    for m in [1, 2, 4]
    for s in [0, m]
]


def pack(left):
    if not left:
        yield set()
        return
    a = min(left)
    for j in [1, 2, 4, 8]:
        if a ^ j not in left:
            continue
        for S in pack(left - {a, a ^ j}):
            if not any(
                (EDGES[i][0] ^ EDGES[i][1]) == j and (EDGES[i][0] ^ a).bit_count() == 1
                for i in S
            ):
                yield S | {EDGES.index((a, a ^ j))}


def forest(S):
    comp = list(range(16))
    for k in S:
        a, b = EDGES[k]
        i, j = comp[a], comp[b]
        if i == j:
            return False
        comp = [i if v == j else v for v in comp]
    return True


def minimum():
    for m in range(1, 1 << 15):
        internal = [
            i for i, (a, b) in enumerate(EDGES) if ((m >> a) ^ (m >> b)) & 1 == 0
        ]
        if len(internal) == 14 and forest(internal):
            yield internal


def shortest(x):
    # Insert edges one by one. The last inserted edge of any cycle
    # closes a path in the previous graph, even for zero weights.
    d = [[0 if i == j else 999 for j in range(16)] for i in range(16)]
    best = 999
    for (u, v), w in sorted(zip(EDGES, x, strict=True), key=lambda p: p[1]):
        best = min(best, d[u][v] + w)
        d = [
            [
                min(d[i][j], d[i][u] + w + d[v][j], d[i][v] + w + d[u][j])
                for j in range(16)
            ]
            for i in range(16)
        ]
    return best


def lift(vertical, layer):
    return [
        vertical[i] if j == i + 8 else layer[H.index((i % 8, j % 8))] for i, j in EDGES
    ]


def budget26():
    """Try every reflection-invariant weight layout at exact cost 26, up to 3 per edge.

    A smaller symmetric solution already needs >=26 by the odd bound. Capping
    at 3 keeps every weighted-girth constraint, so a solution with larger
    entries would yield a forbidden lower-cost design.
    """
    inspected = 0
    for v in product(range(4), repeat=8):
        if sum(v) > 8 or sum(v) % 2:
            continue
        low = [max(0, (4 - v[i] - v[j]) // 2) for i, j in H]
        spare = (26 - sum(v)) // 2 - sum(low)
        if spare < 0:
            continue
        gaps = [max(0, 3 - sum(low[i] for i in row)) for row in F]
        if sum(gaps) > 2 * spare:
            continue
        for extra in combinations_with_replacement(range(len(H)), spare):
            h = [r + extra.count(i) for i, r in enumerate(low)]
            if any(sum(h[i] for i in row) < 3 for row in F):
                continue
            inspected += 1
            assert shortest(lift(v, h)) < 3
    return inspected


def retire():
    # Pilot tree drops the first positive bit.
    tree = [EDGES.index((v & (v - 1), v)) for v in range(1, 16)]

    def path(v):
        while v:
            yield tree[v - 1]
            v &= v - 1

    cuts = [
        set(path(a)) ^ set(path(b)) for i, (a, b) in enumerate(EDGES) if i not in tree
    ]
    for k in range(1, 16):
        ans = [
            s
            for s in combinations(tree, k)
            if all(slot.intersection(s) for slot in cuts)
        ]
        if ans:
            w = [int(i not in tree or i in ans[0]) for i in range(32)]
            assert shortest(w) == 2
            return [tree, ans[0], len(ans)]
    raise AssertionError


def run():
    opt = list(minimum())
    assert len(opt) == 384
    flip = [EDGES.index(tuple(sorted((a ^ 8, b ^ 8)))) for a, b in EDGES]
    assert all({flip[i] for i in missing} != set(missing) for missing in opt)
    choices = list(pack(set(range(16))))
    assert len(choices) == 8
    first = choices[0]
    second = next(p for p in choices if not p & first)
    sizes = [
        [int(i not in opt[0]) for i in range(32)],
        [int(i not in first) for i in range(32)],
        [1] * 32,
        [1 + int(i in first) for i in range(32)],
        [1 + int(i in first | second) for i in range(32)],
    ]
    for k, x in enumerate(sizes, 2):
        assert shortest(x) == k and sum(x) == (18 if k == 2 else 8 * k)

    sym = [
        [
            int(i not in {0, 20, 1, 21, 2, 22, 10, 27, 15, 30, 17, 31})
            for i in range(32)
        ],
        lift((0, 1, 1, 2, 1, 2, 2, 0), [1, 1, 1, 1, 0, 0, 1, 1, 1, 0, 1, 1]),
        [1] * 32,
        lift((1, 2, 2, 1, 2, 1, 1, 2), [2, 1, 1, 1, 1, 1, 2, 1, 1, 1, 2, 1]),
        lift((3, 1, 1, 1, 1, 1, 1, 3), [1 if i == 0 or j == 7 else 2 for i, j in H]),
        lift((0, 3, 3, 2, 3, 2, 2, 1), [3, 2, 2, 1, 1, 1, 2, 2, 1, 1, 3, 2]),
    ]
    for k, x in enumerate(sym, 2):
        assert shortest(x) == k and x == [x[i] for i in flip]
        assert sum(x) == [20, 27, 32, 42, 48, 58][k - 2]
    return {
        "edges": EDGES,
        "free": sizes,
        "symmetric": sym,
        "checked26": budget26(),
        "retained": retire(),
        "balanced": sorted([sorted(v) for v in choices]),
        "induced": len(opt),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    args.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")

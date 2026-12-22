"""Minimum mismatch via weighted matching on forced initial fibres."""

from ..shared_fold import lower, groups, CORE, PAIR, intersections
from .common import get, past
from functools import cache
from collections import Counter


def solve(A, B):
    # A vertex on each side per compulsory host. Common initial states
    # select a matching of those hosts, with weight equal to saved literals.
    edges = {
        (i, j): sorted(g & h) for i, g in enumerate(A) for j, h in enumerate(B) if g & h
    }
    out = []
    while edges:
        L = {min(edges)[0]}
        while True:
            R = {j for i, j in edges if i in L}
            S = {i for i, j in edges if j in R}
            if L == S:
                break
            L = S
        block = sorted((i, j, edges.pop((i, j))) for i, j in list(edges) if i in L)
        left = sorted(L)

        @cache
        def value(t, mask):
            if t == len(left):
                return 0
            return max(
                [value(t + 1, mask)]
                + [
                    len(v) + value(t + 1, mask | 1 << j)
                    for i, j, v in block
                    if i == left[t] and not mask >> j & 1
                ]
            )

        d = sum(len(v) for _, _, v in block) - value(0, 0)
        if d:
            out.append([d, block])
    return out


def run(times, inputs):
    z = get("fold")
    cells = past(24, "dispatch")["cells"]
    lo = lower(groups(), cells)
    cases = [(g, g) for g in [PAIR, *[(i,) for i in CORE if i not in PAIR]]] + lo[
        "special"
    ]

    def outside(v):
        return all(not all(intersections([v, *now], cells)) for now, _ in cases)

    small = []
    big = []
    for d, large in zip(past(37, "fold"), z["oriented"]):
        g = [set(v) for v in d["private"] if set(v) & set(lo["excluded"])]
        assert len(g) == 214
        small.append([{v for v in group if outside(v)} for group in g])
        assert all(small[-1])
        cnt = Counter(v for group in large["groups"] for v in group)
        big.append([{v for v in group if cnt[v] == 1} for group in large["groups"]])
    return [solve(*small), solve(*big)]

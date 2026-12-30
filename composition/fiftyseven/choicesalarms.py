"""Forecast: the six common inputs of one split force the 35 peak even on detours.

Test by rejecting every other release plane at 1016, then Optimize actual sums
without requiring a single fixed order of the four edits on each arm.
"""

from collections import defaultdict
from functools import cache
from itertools import combinations, pairwise

from ..fiftysix.shortmoves import Verify, corners, legal, overlap
from .choicesbase import archive, normalized, past


def groups(S, mask):
    g = defaultdict(list)
    while mask:
        i = mask & -mask
        mask ^= i
        label = tuple(j for j, (_, L, _) in enumerate(S.terms) if i & L)
        g[label].append(i.bit_length() - 1)
    return list(g.values())


def layers(S):
    names = sorted({t for D, _, _ in S.terms for t in D})

    def cost(W):
        return S.p.base - sum(v for D, _, v in S.terms if D <= set(W))

    both = min(cost(W) for W in combinations(names, 2) if legal(W))
    live = [
        frozenset(W) for W in combinations(names, 3) if legal(W) and cost(W) <= 1016
    ]
    assert both > 1016 and len(live) == 2
    return both, live


def replay(S, a, b, cap, prefix, script):
    arms = corners[a]
    y = S.sums(arms)
    trace = [y]
    for e in script:
        if isinstance(e, int):
            y ^= 1 << e
        else:
            t, r, u = e
            assert (t, r) in arms and (t, u) not in arms and not (S.splits[t, r] & y)
            arms = arms - {(t, r)} | {(t, u)}
        assert legal(arms) and not y & ~S.sums(arms)
        trace.append(y)
    assert arms == corners[b] and y == S.sums(arms)
    d = [S.diagnostic(t, cap, prefix) for t in trace]
    assert None not in d
    w = 0
    g = []
    for y, v in zip(trace[::-1], d[::-1], strict=True):
        w = v | (y & w)
        g.append(w.bit_count())
    return [
        [S.prices(y)[0], v.bit_count(), k]
        for y, v, k in zip(trace, d, g[::-1], strict=True)
    ]


def phase(S, start, goal, after):
    """All monotone scripts. Keep a minimum for each exact future guard at entry."""
    partition = groups(S, start ^ goal)
    flips = [sum(1 << i for i in p) for p in partition]

    def d(y):
        return S.diagnostic(y, 1016, False)

    @cache
    def solve(y):
        C = d(y)
        if C is None:
            return {}, None
        if y == goal:
            guard = C | (y & after)
            return {guard: (guard.bit_count(), ())}, (C.bit_count(), ())
        current = None
        future = {}
        for mask in flips:
            todo = mask & (y ^ goal)
            if not todo:
                continue
            bit = todo & -todo
            move = (bit.bit_length() - 1,)
            options, im = solve(y ^ bit)
            if im is None:
                continue
            candidate = C.bit_count() + im[0], move + im[1]
            if current is None or candidate < current:
                current = candidate
            for z, (v, path) in options.items():
                guard = C | (y & z)
                k = guard.bit_count() + v, move + path
                if guard not in future or k < future[guard]:
                    future[guard] = k
        return future, current

    values, best = solve(start)
    assert list(values) == [d(start) | (start & after)]
    persistent = values[d(start) | (start & after)]
    count = solve.cache_info().currsize
    solve.cache_clear()
    return [best, persistent], count, [len(g) for g in partition]


def _report():
    S = Verify()
    X, Y, Z = corners[1], corners[0], corners[2]
    first = X & Y
    final = Z & Y
    both, live = layers(S)
    assert set(live) == {first, final}
    B = S.sums(first)
    F = S.sums(final)
    d = lambda t: S.diagnostic(t, 1016, False)
    incoming = S.splits[16, 319]
    core = next(
        S.pack([S.all[i] for i in p]) for p in groups(S, incoming) if len(p) == 6
    )
    assert core & d(F) == core and not d(B) & core
    assert all(L & core == core for D, L, _ in S.terms if (16, 319) in D)
    assert not (d(F) & B) & ~d(B)
    retained = overlap(S)
    assert retained[1] == 35
    ends = [S.sums(X), B, F, S.sums(Z)]
    pieces = [phase(S, x, y, d(y)) for x, y in pairwise(ends)]
    scripts = []
    for i in range(2):
        paths = [p[0][i][1] for p in pieces]
        moves = [*paths[0], [16, 343, 319], *paths[1], [64, 245, 346], *paths[2]]
        trace = replay(S, 1, 2, 1016, False, moves)
        totals = list(map(sum, zip(*trace, strict=True)))
        peak = list(map(max, zip(*trace, strict=True)))
        assert totals[1 + i] == sum(p[0][i][0] for p in pieces)
        scripts.append([totals, peak, moves, trace])
    old = past(56, "shortmoves")
    test = next(row for row in old["tests"] if row[:6] == [True, 1021, 2, 3, 0, 0])
    assert old["addresses"] == list(map(list, S.all)) and test[6:8] == [91, 79]
    way = old["scripts"][test[-1]]
    trace = replay(S, 2, 3, 1021, True, way)
    assert len(way) == 79 and all(d == g == 0 for n, d, g in trace)
    return {
        "bound": both,
        "planes": [sorted(z) for z in live],
        "steps": pieces,
        "core": [i for i in range(core.bit_length()) if core >> i & 1],
        "scripts": scripts,
        "detour": [test[-1], trace],
    }


def run(times=None, inputs=None):
    return normalized(_report())


if __name__ == "__main__":
    archive("alarms", run)

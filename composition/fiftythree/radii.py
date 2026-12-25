"""Tighten the independent floors, then verify every surviving Pareto point."""

from collections import Counter
from functools import cache

from ..fiftytwo.calendar import shrink, uniform
from ..fortysix.compiler import c, graph, model
from ._forests import edit, unrank


def cost(h):
    return max(0, h - 14), max(0, h - 15)


def frontier(values):
    out = []
    for q in sorted(values):
        if not any(all(u <= v for u, v in zip(t, q, strict=True)) for t in out):
            out.append(q)
    return out


def physical(t, path):
    ops, left, _, users = model(t, 0)
    c.replay(t, path)
    slots = []
    for i in (*path, 0):
        live = [x for x, v in users.items() if not x & left and v & (left | 1)]
        assert len(live) <= 17
        slots.append(
            (max(len(live) - 14, 0), [x for x in live if not ops.get(i, 0) & x])
        )
        if i:
            assert left >> i & 1 and not left & ops[i]
            left ^= 1 << i
    assert not left
    b, q = uniform(slots)
    d, r = uniform(shrink(slots))
    assert all(not x & ~y for x, y in zip(r, q, strict=True))
    for L, S, m in [(slots, q, b), (shrink(slots), r, d)]:
        assert all(
            w.bit_count() == k and not w & ~sum(A)
            for (k, A), w in zip(L, S, strict=True)
        )
        assert m == sum((u & ~v).bit_count() for u, v in zip(S, [0] + S))
    return (sum(map(int.bit_count, q)), sum(map(int.bit_count, r)), b, d), q, r


def refine(index):
    moves, t = edit(unrank(index))
    full, L, E, V = graph(t)
    freq = Counter()

    @cache
    def solve(m):
        a, b = cost(len(L(m)))
        if not m:
            return {(a, b, 0, 0): (1, ())}
        result = {}
        for i, y in E(m):
            c, d = cost(len(L(y)))
            for (p, q, r, s), (count, path) in solve(y).items():
                key = (p + a, q + b, r + max(0, c - a), s + max(0, d - b))
                if key not in result:
                    result[key] = (count, (i, *path))
                else:
                    result[key] = (count + result[key][0], result[key][1])
        H = frontier(result)
        freq[len(H)] += 1
        return {k: result[k] for k in H}

    cases = []
    for (a, b, r, s), (n, p) in solve(full).items():
        q = (a, b, r + 1, s)
        z, U, W = physical(t, p)
        cases.append([q, n, p, z, U, W])
    for f in (L, E, V, solve):
        f.cache_clear()
    return {
        "index": index,
        "edits": moves,
        "program": t,
        "states": sorted(freq.items()),
        "cases": cases,
    }


def run(times, inputs):
    # All exposed vertices, and the two cases where marginal minima alone
    # would fail to certify the joint frontier.
    return [
        refine(i)
        for i in [858594, 858579, 858573, 859803, 902328, 859788, 864399, 141474]
    ]

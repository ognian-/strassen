"""Exact cutwidth with live batches. Compare all cheapest projected outputs."""

import json
from functools import cache

from ..fortynine.shapes import best, size
from .common import old
from .minors import routes


def bill(T, width):
    N = len(T)
    m = 0
    for t in T:
        m |= t

    def steps(left):
        return min(width - (N - left) % width, left)

    @cache
    def active(x):
        return 0 if not x else T[(x & -x).bit_length() - 1] | active(x & (x - 1))

    full = (1 << N) - 1

    def load(x):
        return (active(x) & active(full ^ x)).bit_count() + steps(x.bit_count())

    trials = []
    for peak in range(width, m.bit_count() + width + 1):
        dead = set()

        def visit(x, *, dead=dead, peak=peak):
            if not x:
                return ()
            if x in dead or load(x) > peak:
                return None
            dead.add(x)
            children = {}
            for i, t in enumerate(T):
                if x >> i & 1:
                    children.setdefault(t, x ^ (1 << i))
            for y in sorted(children.values(), key=load):
                r = visit(y)
                if r is not None:
                    return (T[(x ^ y).bit_length() - 1], *r)

        word = visit(full)
        trials.append(len(dead))
        if word:

            def union(S):
                v = 0
                for t in S:
                    v |= t
                return v

            assert sorted(word) == list(T)
            assert (
                max(
                    (union(word[:i]) & union(word[i:])).bit_count() + steps(N - i)
                    for i in range(N)
                )
                == peak
            )
            active.cache_clear()
            return [peak, word, trials]


def run(times, inputs):
    sources = [r[1] for r in old("stacking")]
    sources.extend(
        row[5]
        for _, _, rows in json.loads((inputs / "coupling.json").read_text())["stacks"]
        for row in rows
    )
    out = []

    @cache
    def fee(T, k):
        return bill(T, k)

    for t in sources:
        _c, _W, R = routes((4, 3, 4), tuple(map(tuple, t)), 1, 2, (4, 4), (8, 8))
        out.append(
            [
                [
                    size(G),
                    len(G),
                    [
                        min(fee(tuple(sorted(t[2] for t in V)), k) for V in G)
                        for k in [1, 2]
                    ],
                ]
                for G in R
            ]
        )
        best.cache_clear()
    return out

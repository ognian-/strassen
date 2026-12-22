"""Distinguishing traces for four-layer states with exact action price gaps."""

from ..thirtythree import smooth
from ..thirtyseven.common import get
from functools import cache
from collections import Counter


def run(times, inputs):
    ids = {}
    roots = Counter()
    pairs = Counter()
    examples = []

    @cache
    def colour(menu, k, r, remaining, floor):
        actions = [
            (max(floor, h.need), x, h.spent, u, v)
            for x, (h, u, v) in menu(k, r).items()
            if h.need <= remaining
        ]
        best = min((t[0] for t in actions), default=None)
        desc = tuple(
            sorted(
                (
                    x,
                    q - best,
                    tuple(
                        colour(menu, w, r - a, remaining - c, max(0, floor - c))
                        if w
                        else -1
                        for a, w in enumerate((v, u))
                    ),
                )
                for q, x, c, u, v in actions
            )
        )
        return ids.setdefault(desc, len(ids))

    def visit(menu, f, g, k, r, b, z):
        labels = []
        for t in (f, g):
            assert b >= t.need
            i = colour(menu, k, r, b - t.spent, max(0, t.need - t.spent))
            key = (k, r, b, t.need, t.spent)
            roots[key, i] += 1
            labels.append(i)
        same = f != g and f.at(z[0]) == g.at(z[0]) and f.at(z[-1]) == g.at(z[-1])
        pairs[same, labels[0] == labels[1]] += 1
        if same and labels[0] != labels[1]:
            examples.append([k, r, b, labels])

    smooth.run(times, inputs, visit)
    # Finite trace depth. Count each pair at its first distinguishing level.
    weights = Counter(i for k, i in roots)

    def ties(groups):
        return sum(n * (n - 1) // 2 for n in groups.values())

    descs = list(ids)
    traces = []
    layers = []

    def distinguish(i, j, d):
        A = {x: (q, g) for x, q, g in descs[i]}
        B = {x: (q, g) for x, q, g in descs[j]}
        if d == 1:
            x = next(
                x
                for x in sorted(A.keys() | B.keys())
                if A.get(x, (None,))[0] != B.get(x, (None,))[0]
                or tuple(t < 0 for t in A[x][1]) != tuple(t < 0 for t in B[x][1])
            )
            return [[x, A.get(x), B.get(x)]]
        for x in A:
            for a, (u, v) in enumerate(zip(A[x][1], B[x][1])):
                if u >= 0 and layers[d - 2][u] != layers[d - 2][v]:
                    return [[x, a, u, v], *distinguish(u, v, d - 1)]
        raise AssertionError

    prev = ties({0: len(roots)})
    levels = []
    colours = [0] * len(ids)
    while True:
        ranks = {}
        nxt = []
        for signature in ids:
            key = tuple(
                (x, paid, tuple(colours[j] if j >= 0 else -1 for j in g))
                for x, paid, g in signature
            )
            nxt.append(ranks.setdefault(key, len(ranks)))
        layers.append(nxt)
        first = {}
        for k, i in roots:
            w, j = first.setdefault(colours[i], (k, i))
            if nxt[i] != nxt[j]:
                traces.append([k, i, w, j, distinguish(i, j, len(layers))])
                break
        fresh = Counter(nxt[i] for k, i in roots)
        n = ties(fresh)
        levels.append([len(ranks), len(fresh), prev - n])
        if len(ranks) == len(ids):
            break
        assert len(levels) < 100
        colours = nxt
        prev = n
    assert n == ties(weights)
    return dict(
        pairs=sorted(pairs.items()),
        old=len(get("smooth")["results"]),
        states=len(roots),
        levels=levels,
        mergers=n,
        examples=examples[:5],
        traces=traces,
    )

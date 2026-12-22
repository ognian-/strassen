"""Acyclic partition refinement with paid ties on the four-layer sample."""

from ..thirtythree import smooth
from .common import get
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
                    q == best,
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
    )

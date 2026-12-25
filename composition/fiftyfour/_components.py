"""Factor the RDIC source lattice by the potential split graph."""

from collections import defaultdict
from copy import copy
from functools import cache
from itertools import combinations

from ._rdic import Trial


def pieces(src):
    # Which tags can affect an incoming group or the downstream bill of
    # a one-address patch? Propagate first forward, then backward.
    pred = defaultdict(set)
    own = defaultdict(set)
    tips = {k: {y for y, *_ in src.routes[k]} for k in src.bad}
    for k, i in src.use:
        if k in tips:
            own[k].add(i)
        for y, *_ in src.routes[k]:
            own[y].add(i)
            if k in tips:
                pred[y].add(k)

    @cache
    def before(k):
        return own[k].union(*(before(a) for a in pred[k]))

    @cache
    def tags(k):
        return before(k).union(*(tags(a) for a in tips[k]))

    sets = {frozenset(tags(k)) for k in tips}
    maximal = sorted(sorted(s) for s in sets if not any(s < t for t in sets))
    groups = []
    for s in maximal:
        new = set(s)
        for h in groups.copy():
            if new & h:
                new.update(h)
                groups.remove(h)
        groups.append(new)
    groups = sorted(sorted(g) for g in groups)
    rank = {a: j for j, a in enumerate(src.use)}
    for g in groups:
        keys = {k for k, i in src.use if i in g}
        assert all((k in keys) == (i in g) for k, i in src.use)
        assert all(y in keys for k in keys for y, *_ in src.routes[k])
        family = copy(src)
        family.use = {a: b for a, b in src.use.items() if a[0] in keys}
        yield family, g, [a for a in maximal if set(a) <= set(g)], rank


def subset(g):
    for n in range(len(g) + 1):
        yield from combinations(g, n)


def rec(src, g, ss, rank):
    v = Trial(src, ss)
    position = {}
    for k, i in src.use:
        position.setdefault((k, i if i in ss else -1), rank[k, i])
    stamps = [position[a] for a, *_ in v.trials]
    assert stamps == sorted(stamps, reverse=True)
    records = []
    for i, (a, p, d, key) in enumerate(v.trials):
        w, b = v.evaluate([i])
        assert w == v.extra
        records.append((key, i, b - v.bill))
    return v, records, stamps


def sweep(v, records, stamps):
    best = min((k for k, i, c in records), default=None)
    tied = []
    for k, i, c in records:
        if k != best:
            continue
        _a, p, d, _key = v.trials[i]
        downstream = sum(q for (t, _), q in v.base.items() if t in d)
        tied.append((i, downstream, p, c, stamps[i]))
    return best, tied

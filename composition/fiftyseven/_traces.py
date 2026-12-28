"""Partial orders of interchanges on a physical trip."""

from collections import Counter
from functools import cache

from ..fiftysix import itinerary as it
from ..fiftysix.highroute import next_step
from ..fiftysix.rebase import invariants


def prerequisites(m, word):
    for i, x in enumerate(word):
        yield sum(1 << k for k, y in enumerate(word[:i]) if abs(x - y) in (0, 1, m))


def least(m, w):
    needs = tuple(prerequisites(m, w))
    todo = (1 << len(w)) - 1
    result = []
    while todo:
        a, j = min(
            (v, i) for i, v in enumerate(w) if todo & (1 << i) and not needs[i] & todo
        )
        result.append(a)
        todo ^= 1 << j
    return tuple(result)


def charts(m, root):
    for cut in sorted(set(range(2 * m)) - set(root)):
        yield tuple((i - 1 - cut) % (2 * m) for i in root)


def classes(m, roots):
    # First choose a chart. Removing a wall always leaves the same
    # commutations: no pair of used indices can straddle the wall.
    records = {}
    for w in roots:
        u = min(least(m, v) for v in charts(m, w))
        records[u] = len({least(m, v) for v in charts(m, w)})
    return records


def ideals(m, word):
    """The order at each ideal is fixed. Count every legal ordering by peak."""
    needs = tuple(prerequisites(m, word))
    todo = (1 << len(word)) - 1
    initial = tuple(range(2 * m))
    states = {0: (initial, 0, Counter({0: 1}))}
    for size in range(len(word)):
        step = {}
        for mask, (p, h, hist) in states.items():
            yield mask, p
            for i, j in enumerate(word):
                bit = 1 << i
                if mask & bit or needs[i] & ~mask:
                    continue
                q, g = next_step(p, j, h)
                a, b, counts = step.setdefault(mask | bit, (q, g, Counter()))
                assert a == q and b == g
                for c, count in hist.items():
                    counts[max(c, g)] += count
        states = step
    p, h, hist = states[todo]
    assert p == initial and not h
    yield None, hist


def move_mask(s, order):
    """Relabel a set of original labels by the inverse of the position map."""
    return sum(1 << i for i, k in enumerate(order) if (s >> k) & 1)


def measurements(m, word, rows):
    return [s for _, _, s, _ in it.walk(m, rows, word)]


def analyse(m, roots, rows=None):
    if rows is None:
        rows = it.setup(m)[3]
    chart = classes(m, roots)
    heights, phases, rank = Counter(), Counter(), Counter()
    wins, count = [], 0
    d = len(next(iter(rows.values())))
    for word, copies in chart.items():
        labels = measurements(m, word, rows)

        @cache
        def value(p, labels=labels):
            return invariants([rows[move_mask(s, p)] for s in labels])

        r, _b, index = value(tuple(range(2 * m)))
        assert r == d
        for mask, p in ideals(m, word):
            if mask is None:
                for h, n in p.items():
                    heights[h, index] += n * copies
            elif mask:
                count += 1
                seen = value(p)
                rank[seen[:2]] += 1
                phases[mask.bit_count(), seen[0]] += 1
                if seen[0] == d:
                    wins.append([list(word), mask, list(p), seen])
    return {
        "representatives": len(roots),
        "spatial_classes": len(chart),
        "traces": sum(chart.values()),
        "orders": sum(heights.values()),
        "by_peak_index": [[*k, v] for k, v in sorted(heights.items())],
        "proper_ideals": count,
        "shift_ranks": [[*k, v] for k, v in sorted(rank.items())],
        "by_date": [
            [j, max(x for i, x in phases if i == j)] for j in range(1, len(roots[0]))
        ],
        "full": wins,
    }

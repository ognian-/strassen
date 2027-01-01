"""Reproduce the degree-33 residual from collision pairs and connected supports."""

from collections import Counter, defaultdict
from itertools import combinations

from .horizons import emit
from .orbit import HARD, TRIPLE, turn


def audit():
    # Build characters directly from the first-coordinate labelling.
    chars = {
        t: tuple(a * t % 33 for a in (19, 7, 13, 10, 28, 22))
        for t in range(1, 33)
        if t % 3 and t % 11
    }
    rows = defaultdict(dict)
    for (t, u), (s, v) in combinations(chars.items(), 2):
        lo = tuple(map(max, zip(u, v)))
        n = 132 - sum(lo)
        if n < 0:
            continue
        for a, b, c, d, e in combinations(range(n + 5), 5):
            z = tuple(
                x + h
                for x, h in zip(
                    lo, (a, b - a - 1, c - b - 1, d - c - 1, e - d - 1, n + 4 - e)
                )
            )
            if max(z) > 32:
                continue
            rows[z][tuple(x - y for x, y in zip(z, u))] = t
            rows[z][tuple(x - y for x, y in zip(z, v))] = s
    touches = Counter(w for row in rows.values() for w in row)
    # A missing occurrence here must belong to a singleton.
    live = set()
    for w, n in touches.items():
        total = sum(all(x + y < 33 for x, y in zip(w, v)) for v in chars.values())
        if total == n:
            live.add(w)
    counts = [len(rows), len(touches), len(live)]
    while True:
        killed = set()
        for row in rows.values():
            r = live.intersection(row)
            if len(r) == 1:
                killed.update(r)
        if not killed:
            break
        live -= killed
        counts.append(len(live))
    links = defaultdict(set)
    blocks = []
    for z, row in rows.items():
        r = live.intersection(row)
        if r:
            for w in r:
                links[w].add(z)
    while live:
        part = {min(live)}
        while True:
            support = set().union(*(links[w] for w in part))
            bigger = set().union(*(live.intersection(rows[z]) for z in support))
            if bigger == part:
                break
            part = bigger
        blocks.append((sorted(part), sorted(support)))
        live -= part
    assert counts == [123780, 85720, 9975, 2680]
    # Matrix columns are fixed. In each possible determinant count tied lightest
    # permutations by the order-five class of each nonzero character.
    square = {pow(3, k, 11) for k in range(5)}
    by_size = Counter()
    left = Counter()
    for words, support in blocks:
        n = len(words)
        by_size[n] += 1
        assert n in (2, 3)
        shuffles = (
            [(0, 1), (1, 0)]
            if n == 2
            else [(0, 1, 2), (1, 2, 0), (2, 0, 1), (0, 2, 1), (2, 1, 0), (1, 0, 2)]
        )
        for selected in combinations(support, n):
            costs = []
            for p in shuffles:
                t = [rows[selected[j]].get(w, 0) for w, j in zip(words, p)]
                if all(t):
                    costs.append(sum(x % 11 in square for x in t))
            if costs and costs.count(min(costs)) == 1:
                break
        else:
            left[min(tuple(sorted(turn(w, r) for w in words)) for r in range(5))] += 1
    assert left == {h: 5 for h in HARD}
    return {
        "counts": counts,
        "by_size": sorted(by_size.items()),
        "late": sorted(left.items()),
    }


def second_minor():
    table = [(29, 0, 1), (32, 25, 4), (23, 16, 28)]
    columns = [tuple(x + y for x, y in zip(w, (0, 1, 2, 0, 0, 0))) for w in TRIPLE]
    for row in table:
        z = {
            tuple(x + t * y % 33 for x, y in zip(w, (19, 7, 13, 10, 28, 22)))
            for w, t in zip(columns, row)
            if t
        }
        assert len(z) == 1 and max(next(iter(z))) <= 32
    u, v, w = table
    costs = [
        sum(t % 11 in (1, 3, 4, 5, 9) for t in term)
        for term in (
            (u[0], v[1], w[2]),
            (u[0], v[2], w[1]),
            (u[2], v[0], w[1]),
            (u[2], v[1], w[0]),
        )
    ]
    assert costs == [1, 2, 2, 3]
    return [table, costs]


def run():
    return {"pair_reconstruction": audit(), "alternate_minor": second_minor()}


if __name__ == "__main__":
    emit(run)

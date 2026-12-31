"""Successful DFS chains have a common paid failure set on these pilots."""

import json
from argparse import ArgumentParser
from functools import cache
from pathlib import Path

from ..fiftynine.spiralwalk import extend, play, program
from ..fiftyseven.rightsets import read
from .movement_walk import LABELS


def prove(row):
    i = row["key"]
    V, ok, root = program(i)
    possible = set()
    flexible = []

    @cache
    def add(m, d):
        if not d or not m:
            return frozenset()
        possible.add((m, d))
        arcs = sorted(V(m)[2])
        if not ok(m, d):
            return frozenset({(m, d, j) for j in arcs}).union(
                *(add(m ^ 1 << j, d - 1) for j in arcs)
            )
        best = next(j for j in arcs if ok(m ^ 1 << j, d - 1))
        choices = [j for j in arcs if j >= 50] if best >= 50 else [best]
        assert all(ok(m ^ 1 << j, d - 1) for j in choices)
        if len(choices) > 1:
            flexible.append([m, d, choices])
        cost = {add(m ^ 1 << j, d - 1) for j in choices}
        assert len(cost) == 1
        failed = [j for j in arcs if j < min(50, best)]
        return next(iter(cost)).union(
            {(m, d, j) for j in failed}, *(add(m ^ 1 << j, d - 1) for j in failed)
        )

    base = root
    fixed = len(V(base)[2])
    for t in (24, 31, 37, 41):
        assert t in V(base)[2]
        base ^= 1 << t
        fixed += len(V(base)[2])
    j = 19 if max(V(base)[2]) >= 50 else 39
    assert min(V(base)[2]) == 19 and ok(base ^ 1 << 19, 2)
    a = add(base ^ 1 << 19, 2)
    assert not a
    first = possible.copy()
    possible.clear()
    add.cache_clear()
    r = root ^ 1 << j
    assert ok(r, 6)
    b = add(r, 6)
    assert not first & possible
    initial = fixed + 2 + 6 + len(b)

    @cache
    def external(m, k):
        score = V(m ^ 1 << k)[:2]

        def earlier(t):
            q = V(m ^ 1 << t)[:2]
            if q == score and t >= 50 and k >= 50:
                assert ok(m ^ 1 << t, 8)
            return q < score or (q == score and t < min(50, k))

        bad = [t for t in V(m)[2] if earlier(t)]
        assert all(not ok(m ^ 1 << t, 8) for t in bad)
        assert ok(m ^ 1 << k, 8)
        return (
            len(V(m)[2])
            + min(8, m.bit_count() - 1)
            + len(add(m ^ 1 << k, 8).union(*(add(m ^ 1 << t, 8) for t in bad)))
        )

    costs = []
    for path in row["paths"]:
        assert path[-1][0] == j
        m = r
        total = initial
        for t in path[-1][1:]:
            total += external(m, t)
            m ^= 1 << t
        assert m == 0 and total == path[2], (i, total, path[2])
        costs.append(total)
    return [i, len(costs), min(costs), max(costs), len(flexible), initial]


def split(row):
    i = row["key"]
    item = next(p for p in row["paths"] if p[1] == LABELS)
    V, ok, m = program(i)
    rules = frozenset(map(tuple, item[-2]))
    seen = set()

    def choices(m, d, opening=0):
        if not m or not d or (m, d, opening) in seen:
            return None
        seen.add((m, d, opening))
        if not ok(m, d):
            return None
        if 0 < opening < 4:
            t = (0, 31, 37, 41)[opening]
            return choices(m ^ 1 << t, d - 1, opening + 1)
        arcs = sorted(V(m)[2])
        good = [j for j in arcs if ok(m ^ 1 << j, d - 1)]
        if good[0] < 50:
            return choices(m ^ 1 << good[0], d - 1)
        possible = []
        for j in good:
            new = rules | {(j, k) for k in good if k != j}
            size, labels = extend(new)
            if size:
                path, work = play(i, labels)
                assert path == tuple(item[-1])
                possible.append([j, size, labels, work])
        assert sum(t[1] for t in possible) == item[0]
        if len(possible) > 1:
            return [m, d, possible]
        return choices(m ^ 1 << possible[0][0], d - 1)

    assert not choices(m ^ 1 << 24, 6, 1)
    m ^= 1 << item[-1][0]
    assert not choices(m, 6)
    for k, j in enumerate(item[-1][1:], 1):
        m ^= 1 << j
        trial = choices(m, 8)
        if trial:
            return [k, *trial]
    raise AssertionError


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    records = read("spiralwalk", 59)["groups"]
    output = {"pilots": [prove(row) for row in records], "split": split(records[1])}
    p.parse_args().out.write_text(json.dumps(output, indent=2) + "\n")

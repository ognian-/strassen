"""Advance announcements for three successive replacement names."""

from collections import defaultdict
from functools import cache
from itertools import product

from ..fortyseven.common import past
from ._write import emit


def cover(V, p, forced, group):
    cells = defaultdict(list)
    for a, b, c in product(range(3), repeat=3):
        if forced and (a == b or b == c):
            continue
        word = (a, b, c)
        key = (
            word
            if group == "ordered"
            else tuple(sorted(word) if group == "counts" else sorted(set(word)))
        )
        cells[key].append(word)
    table = []
    for z, g, T, _B, A in V:
        vals = [
            8 * max(g + T + A[a][0] + A[b][0] + A[c][1] for a, b, c in cell)
            + 5 * p * sum(z)
            for cell in cells.values()
        ]
        table.append((vals, z))
    full = (1 << len(cells)) - 1

    def trial(fee):
        lists = {}
        for vals, z in table:
            hit = sum(1 << j for j, t in enumerate(vals) if t <= fee)
            if hit:
                lists.setdefault(hit, z)
        rows = [
            s for s in sorted(lists) if not any((s | q) == q and s != q for q in lists)
        ]

        @cache
        def rec(left):
            if not left:
                return ()
            b = left & -left
            return min(((s, *rec(left & ~s)) for s in rows if b & s), key=len)

        path = rec(full)
        return [[s, lists[s]] for s in path]

    cost = max(min(row[j] for row, z in table) for j in range(len(cells)))
    worst = min(max(row) for row, z in table)
    out = []
    for t in sorted({v for row, z in table for v in row if cost <= v <= worst}):
        plan = trial(t)
        if not out or len(plan) < len(out[-1][1]):
            out.append([t, plan])
    return out


def run():
    data = []
    for unit, mode, j, V, *_ in past(61, "choicesrenew")["prices"]:
        if unit or mode == "end":
            continue
        for p in [8, 10] if mode == "verified" else [5]:
            for forced in [False, True]:
                for group in ["ordered", "counts", "support"]:
                    results = cover(V, p, forced, group)
                    data.append([mode, p, j, forced, group, results])
    return data


if __name__ == "__main__":
    emit(run)

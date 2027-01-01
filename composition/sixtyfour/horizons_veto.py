"""Belief-state veto costs on a graph with one global score and all channels."""

from collections import defaultdict
from functools import lru_cache
from itertools import product

from ..sixtyone import horizons as V
from ._write import emit


def trial(x, g):
    def edges(v, l):
        if v == "terminal":
            return []
        if v == "H":
            return [(0, "terminal", 0), (0, "terminal", -1)]
        if v == "G":
            return [(0, "H", 0), (1, "terminal", 0)]
        if v == "guess":
            return [(0, "C", 0), (1, "D", 0)]
        if v == "C":
            return [(0, "T", 0), (1, "G", 0)]
        h = 1 - g if v == "D" else g
        first = (
            (1, "terminal", h - 1 if l == "r" else -1)
            if l != "d"
            else (0, "terminal", 0)
        )
        return [first, (0, {"T": "T2", "T2": "H", "D": "terminal"}[v], 0)]

    @lru_cache(None)
    def f(U):
        if len({(2 * z + 1) > 0 for v, l, z in U}) != 1:
            return (99, None)
        if all(v == "terminal" for v, l, z in U):
            return (0, "end")
        choices = []
        for a in ("keep", "dropzero", "dropone"):
            child = defaultdict(set)
            for v, l, z in U:
                for k, (b, w, t) in enumerate(edges(v, l)):
                    if a == ("dropzero", "dropone")[k]:
                        continue
                    child[b].add((w, l, z + t))
            choices.append(
                (int(a != "keep") + max(f(frozenset(C))[0] for C in child.values()), a)
            )
        return min(choices)

    rows = {}
    for v in ["H", "G", "D", "T", "C", "guess"]:
        rows[v] = f(frozenset([(v, "r", 0), (v, "x", x), (v, "d", 12)]))
    return rows


def run():
    return {
        "prefix": [[x, g, trial(x, g)] for x, g in product(range(4), range(2))],
        "lanes": [V.lanes(n) for n in (2, 9, 21)],
        "fixed": V.guard(7, 3),
    }


if __name__ == "__main__":
    emit(run)

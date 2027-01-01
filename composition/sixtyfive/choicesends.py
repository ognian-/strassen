"""Two shared lies on one late weak outsider. Exact physical fresh-word data."""

from functools import cache
from itertools import product

from ..fortyseven.common import past
from ._write import emit


def game(words, bounds, width=6):
    # Each row has an answer and the total remaining number of errors.
    # Row counts are upper sets in the number already spent.
    mask = sum(x << i for i, (w, x, e) in enumerate(words))
    roots = tuple(
        sum((e >= h) << i for i, (w, x, e) in enumerate(words))
        for h in range(len(bounds))
    )
    queries = [
        sum(((w >> q) & 1) << i for i, (w, x, e) in enumerate(words))
        for q in range(width)
    ]

    @cache
    def tree(V, d):
        X = V[0]
        if not X & mask or not X & ~mask:
            return -(int(bool(X & mask)) + 1)
        if any(v and d >= b for v, b in zip(V, bounds)):
            return
        for j, h in enumerate(queries):
            if not X & h or not X & ~h:
                continue
            children = []
            for g in (~h, h):
                branch = tuple((a & g) | b for a, b in zip(V, V[1:] + (0,)))
                t = tree(branch, d + 1)
                if t is None:
                    break
                children.append(t)
            else:
                return [j, *children]

    t = tree(roots, 0)
    saved = tree.cache_info().currsize
    tree.cache_clear()
    return t, saved


def run():
    data = past(54, "hubreads")["masks"]
    count = 0
    for w, x, m in data:
        g = sum(bool(w >> (4 + 2 * i) & 3) << i for i in range(4))
        h = (w & 1) ^ (w >> 3 & 1)
        assert x == int(not h and (g >> (2 * (1 - (w & 1)))) & 3 != 3)
        count += 1
    assert count == 336
    results = []
    for types in (0, 1, 2):  # known, concordant, split
        for other, reported in product((0, 1), repeat=2):
            words = []
            for p in (3, 5, 6, 9, 10, 12):
                for v in range(4) if types else [reported]:
                    x = 0 if p not in (6, 9) else other if p == 6 else not v
                    e = (
                        2
                        if not types
                        else (1 if types == 2 else 2 * (reported == bool(v)))
                    )
                    words.append((p + 16 * v, int(x), e))
            limits = [8, 8, 6] if not types else [9, 9, 8]
            t, n = game(words, limits)
            print(types, other, reported, n, t is not None, flush=True)
            results.append([types, other, reported, n, t])
    known = [(p, int(p == 9), 2) for p in (3, 5, 6, 9, 10, 12)]
    lower = [game(known, [7, 7, 7]), game([(x, y, 1) for x, y, e in known], [4, 4])]
    # One error spent on an exposed split. The old OR at the suspect may be stale either way.
    actual = [
        (w, x, 1)
        for w, x, m in data
        if sum(bool(w >> (4 + 2 * i) & 3) << i for i in range(4)) in (6, 7)
    ]
    lower.append(game(actual, [8, 8], 12))
    print("lower", [(t is None, n) for t, n in lower], flush=True)
    return {"upper": results, "lower": lower}


if __name__ == "__main__":
    emit(run)

"""Two writable phase destinations. Verify the equality classification and tables."""

from collections import Counter
from itertools import combinations, product

from ..fiftyfive.otherorigins import build
from ..fiftyfour.fibrecost import BITS, intersections
from ..fiftysix.oneslot import OUT, labels, repeat
from .rightsets import read


def deficits():
    # Two positions with labels x,y. Run all possible multiplicities of
    # their getters (at most four). Extra colour 3 represents any outside B.
    result = {}
    for mixed in (False, True):
        for d, e in product(range(5), repeat=2):
            cells = {}
            for a, b, x, y in product(range(4), repeat=4):
                if not mixed and (not e or not d):
                    # An unreferenced position cannot be the shared pending
                    # state. Its label is fixed or copies the other one.
                    continue
                if mixed and (not e or not d):
                    # Same argument fixes one label or gives x = y at
                    # coinciding slots, leaving at most two deficits.
                    continue
                left = tuple(sorted([a, x] + [y] * (e if mixed else 1)))
                right = tuple(sorted([b] + d * [x] + [y] * (1 if mixed else e)))
                cells.setdefault((left, right), set()).add((a, b))
            largest = max(map(len, cells.values()), default=0)
            assert largest <= 3
            if largest == 3:
                assert d == e == 1
                for (u, v), pairs in cells.items():
                    if len(pairs) == 3:
                        assert u == v and pairs == {(t, t) for t in u}
        result["mixed" if mixed else "same"] = 3
    return result


def run():
    data = read("fibrecost", 54)["groups"]
    C = read("dispatch", 24)["cells"]
    old = read("oneslot")
    sizes = {v[3]: n for v, _, n, _ in data}
    assert len(old["pairs"]) == 269 and len(old["obstructions"]) == 241
    assert all((511 ^ x).bit_count() <= 3 for x, n in sizes.items() if n == 3)
    assert all((511 ^ x).bit_count() >= 2 for x, n in sizes.items() if n == 3)
    mixed = []
    for r, s in combinations(OUT, 2):
        u = 511 ^ r ^ s
        possibles = [
            h for h in OUT if h not in (r, s) and sizes[u ^ h] == 3 and sizes[u] == 3
        ]
        assert len(possibles) <= 1
        if possibles:
            mixed.append([r, s, *possibles])
    for v, _, n, _ in data:
        if n == 4:
            for x in v[:3]:
                assert not all(intersections([x, v[3]], C))
    raw = {}
    for b, drops, _, _ in old["banks"]:
        for drop in drops:
            groups, tab, _ = build(data, C, drop)
            assert len(groups) == len(tab) == 248 and repeat(groups, tab, C)[0]
            x, y = labels(tab)
            assert x == y and Counter(sizes) - Counter(x) == Counter([drop[0] | 258])
            raw[tuple(drop)] = (groups, tab)
    tables = []
    for b, drops, pairs, _ in old["banks"]:
        assert len(drops) == 14 and len(pairs) == 91
        trials = []
        # All original triples, all three choices of the missing side.
        # Move the two retained root sides to common slots 246 and 247.
        for trio in combinations(drops, 3):
            fixed = None
            destinations = []
            j = BITS.index(b ^ 258)
            for drop in trio:
                left = [x for x in trio if x != drop]
                # Base tables are shared across triples. Replay each one
                # only once, then verify every actual relabelling.
                groups, tab = raw[tuple(drop)]
                seen = [groups.index(x) for x in left]
                order = [x for x in range(248) if x not in seen] + seen
                inv = {x: k for k, x in enumerate(order)}
                w = [[inv[y] for y in tab[x]] for x in order]
                destinations.append([row[j] for row in w[-2:]])
                for row in w[-2:]:
                    row[j] = -1
                if fixed is None:
                    fixed = w
                assert fixed == w
            trials.append([trio, destinations])
        tables.append([b, len(trials), trials[0], trials[-1]])
    return {"upper": deficits(), "nonphase_candidates": mixed, "banks": tables}

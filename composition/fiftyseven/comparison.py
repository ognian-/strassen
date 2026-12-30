"""What does the choice of a particular optimal first bit cost later?"""

from itertools import combinations

from ._notices import RADII
from .contextdate import BAD, SETS, U, bits, costs, labels


def full(first):
    """Cover the edges of K6 by cyclically doubling each of three pairs."""
    outside = list(bits(U ^ first))
    groups = [outside[i : i + 2] for i in range(0, 6, 2)]
    return [
        (*bits(first), *groups[i - 1], x) for i in range(3) for x in groups[(i + 1) % 3]
    ]


def choose(r, a, b, threshold):
    x = (r & a).bit_count()
    if threshold:
        return b if x >= 2 or (x == 1 and r.bit_count() == 1) else a
    return a if x <= (r & b).bit_count() else b


def check(table, a, b, c, threshold):
    menus = {
        a: full(a),
        b: [(*bits(b), *bits(d)) for d in ((c,) if threshold else (a, c))],
    }
    branches = []
    for first, words in menus.items():
        cases = [r for r in SETS if choose(r, a, b, threshold) == first]
        for r in cases:
            row = table[U ^ r]
            assert min(row[sum(w)] for w in words) == row[0]
        counts = [len({w[:k] for w in words}) for k in range(3, 7)]
        # Find every pair compelled to remain free in at least one history.
        forced = {}
        for r in cases:
            row = table[U ^ r]
            common = U
            for p in SETS:
                if p & first == first and p.bit_count() == row[0] == row[p]:
                    common &= U ^ p
            assert common != U
            if common.bit_count() == 2:
                forced.setdefault(common, r)
        want = {x | y for x, y in combinations(bits(U ^ a), 2)}
        if first == b:
            want = {
                x | y
                for d in ((a,) if threshold else (a, c))
                for x, y in combinations(bits(d), 2)
            }
        assert set(forced) == want
        branches.append(
            {
                "first": labels(first),
                "cases": len(cases),
                "forced_omissions": {
                    labels(pair): labels(r) for pair, r in sorted(forced.items())
                },
                "paths": ["".join(map(labels, w)) for w in words],
                "sizes": counts,
            }
        )
    return {
        "branches": branches,
        "sizes": [sum(g["sizes"][j] for g in branches) for j in range(4)],
    }


def run(times, inputs):
    table = {s: costs(s) for s in SETS}
    a, b, c = RADII
    assert all(all((r & d).bit_count() == 1 for d in RADII) for r in BAD)
    for x, y in combinations(RADII, 2):
        assert len({r & (x | y) for r in BAD}) == 9
    return {
        "compare": check(table, a, b, c, False),
        "reversed_tie": check(table, b, a, c, False),
        "threshold": check(table, a, b, c, True),
    }

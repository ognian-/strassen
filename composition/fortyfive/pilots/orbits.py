"""PYTHONPATH=. python -B /path/to/orbits.py"""

import json
from collections import Counter
from itertools import combinations
from pathlib import Path

from composition.twentyeight.double import exchange, freeze

rows = json.loads(Path("artifacts/campaign44/lift.json").read_text())


def dot(x, y):
    return (x & y).bit_count() % 2


def merged(current):
    for i, j in combinations(range(len(current)), 2):
        legs = [k for k in range(3) if current[i][k] != current[j][k]]
        if len(legs) > 1:
            continue
        z = list(current)
        t = list(z[i])
        del z[j]
        del z[i]
        if legs:
            k = legs[0]
            t[k] ^= current[j][k]
            z.append(t)
        yield z


def cover(row, limit):
    i, a, v, move, (_, _, terms) = row
    b, c = (a + 1) % 3, (a + 2) % 3
    block = [t[:] for t in terms[:-1]]
    for t in block:
        if t[a] & (v & -v):
            t[a] ^= v
    states = [freeze(block)]
    seen = set(states)
    tests = 0
    from functools import cache

    @cache
    def outer(u, w):
        return sum(w << (9 * j) for j in range(9) if u >> j & 1)

    target = 0
    for t in terms:
        if t[a] & (v & -v):
            target ^= outer(t[b], t[c])

    def reduction(matrices):
        piv = {}

        def reduce(q):
            while q and q.bit_length() in piv:
                q ^= piv[q.bit_length()]
            return q

        for pair in matrices:
            q = reduce(outer(*pair))
            if q:
                piv[q.bit_length()] = q
        r = reduce(target)
        if not r:
            return None
        mask = 1 << (r.bit_length() - 1)
        # Back-substitute with that one free coordinate set.
        for k in sorted(piv):
            if dot(mask, piv[k]):
                mask |= 1 << (k - 1)
        assert all(not dot(outer(*pair), mask) for pair in matrices) and dot(
            mask, target
        )
        return mask

    pivots = []
    hits = []
    for current in states:
        matrix = [(t[b], t[c]) for t in current]
        if not any(all(not dot(outer(*p), z) for p in matrix) for z in pivots):
            W = reduction(matrix)
            if W is None:
                hits.append(current)
            else:
                pivots.append(W)
        for alt in ((z for move, z in exchange(current)), merged(current)):
            for child in alt:
                tests += 1
                y = freeze(child)
                if y not in seen:
                    states.append(y)
                    seen.add(y)
                    if len(seen) > limit:
                        return [i, a, len(seen), None]
    pairs = sorted({(t[b], t[c]) for q in states for t in q})

    # Retain exactly those dual decomposable contractions absent from all supports.
    def masks(n):
        return {
            x: sum(1 << j for j, t in enumerate(pairs) if dot(t[n], x))
            for x in range(1, 512)
            if dot(terms[-1][[b, c][n]], x)
        }

    left, right = masks(0), masks(1)
    R = [(x, y) for x, g in left.items() for y, h in right.items() if not g & h]
    witness = min(R, key=lambda q: (sum(x.bit_count() for x in q), q), default=None)
    return [
        i,
        a,
        len(seen),
        tests,
        dict(Counter(map(len, seen))),
        len(pairs),
        len(R),
        witness,
        reduction(pairs),
        pivots,
        hits,
    ]


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(3) as pool:
        print(json.dumps(list(pool.map(cover, rows, [100000] * len(rows)))))

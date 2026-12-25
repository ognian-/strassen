"""Exact distances of legal swaps with arbitrary intervening replacements."""

from collections import Counter
from itertools import combinations

from ..fiftythree.owners import sources
from ._crossing import charts, checks, projected
from ._dates import Book, read
from ._swap import assignment, locations, lower, visits, within


def certify(B, i, j, D, S, profile, cap):
    # A shorter indirect route never omits both and never hands off.
    indirect = lower(*profile, True)
    assert indirect >= cap, (i, j, D, indirect, cap)
    # Any other route has a gap or a handover with r fresh addresses.
    # In either case the changed positions outside the two endpoint
    # positions and the other deleted originals cost two edits each.
    tests = []
    done = {}
    for charge in range(3, cap):
        r, hand = divmod(charge, 2)
        holes = sorted({hs for hs, v in charts(B, i, j, S, r, hand)})
        for hs in holes:
            slots = [a for a in range(83) if a not in hs and a not in (i, j)]
            for rest in combinations(slots, (cap - 1 - charge) // 2):
                key = tuple(sorted(hs + rest))
                if key not in done:
                    v = projected(B, i, j, key, cap - 1)
                    assert v >= cap, (i, j, key, D, v, cap)
                    done[key] = v
        tests.append([charge, holes])
    return [indirect, tests, sorted(Counter(done.values()).items())]


def solve(B):
    S = locations(B)
    price = Counter()
    records = []
    unresolved = []
    for i, j, D, profile in visits(B, range(83)):
        cert = []
        path = assignment(B, i, j, D, S)
        if not path:
            path = within(B, i, j)
            assert path and len(path) >= D
            for w in range(max(D, 4), len(path)):
                _test, new = checks(B, i, j, S, w)
                if new:
                    path = new
                    break
            if len(path) > D:
                cert = certify(B, i, j, D, S, profile, len(path))
            unresolved.append([i, j, D, len(path)])
        assert len(path) >= D
        q = B.P[:]
        peak = 95
        for t, x in path:
            assert q[t] != x
            q[t] = x
            out = read(q, B.H, B.initial)
            assert out is not None
            peak = max(peak, out[0])
        q[i], q[j] = q[j], q[i]
        assert q == B.P
        price[len(path)] += 1
        records.append([i, j, D, path, peak, cert])
    return {
        "hist": sorted(price.items()),
        "initial_misses": unresolved,
        "swaps": records,
    }


def run(times, inputs):
    P, L = sources()
    return [solve(Book(P, F)) for F in L]

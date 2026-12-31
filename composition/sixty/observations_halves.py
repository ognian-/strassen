"""Equality on the physical seven-bit boards and two longer Hamming boards."""

from collections import Counter
from itertools import combinations

from ..fiftyseven.choicesbase import past


def columns(t):
    return [i for i in range(1, 8) if (i & t).bit_count() % 2]


def seven():
    census = Counter()
    for old, other, new, changed, packed in past(60, "observations_paths")["matching"]:
        q = [(x ^ y).bit_length() for x, y in zip(old, new, strict=True)]
        assert all((x ^ y) == 1 << (a - 1) for x, y, a in zip(old, new, q, strict=True))
        good = []
        for t in range(1, 8):
            S = columns(t)
            if set(q) <= set(S):
                W = sum(1 << (j - 1) for j in S)
                assert len({x & ~W for x in old}) == 8
                if packed:
                    assert len(set(q)) == 1
                else:
                    assert set(q) == set(S)
                    assert len({x & W for x in new}) == 1
                good.append(t)
        assert good
        census[(len(good), len(set(q)), packed)] += 1
    return [[*x, k] for x, k in sorted(census.items())]


def squares(m):
    # Fix the affine half with leading bit 1. Its internal direction
    # labels are all nonzero lower indices.
    r = (1 << (m - 1)) - 1
    U = range(1, r + 1)
    H = []
    for a, b in combinations(U, 2):
        acts = []
        for i in (0, a):
            for j in (0, b):
                z = (1 << 0) ^ (1 << a) ^ (1 << i) ^ (1 << (i ^ b))
                w = (1 << 0) ^ (1 << b) ^ (1 << j) ^ (1 << (j ^ a))
                if z == w:
                    acts.append([i, j])
        assert acts == [[0, 0], [a, b]]
        H.append(len(acts))
    # Direct anchors. Unit coordinates j use nonzero label j+1.
    names = range(1, 2 * r + 2)
    joins = [
        [
            ((1 << (a - 1)) ^ (1 << (t - 1)) ^ (1 << ((a ^ t) - 1)))
            for a in names
            if a < t ^ a
        ]
        for t in names
    ]
    assert all(len(e) == r for e in joins)
    top = r + 1
    old = []
    for collapse in (0, 1):
        chart = [(0, 0)]
        for a in U:
            chart += [(x ^ (1 << (a - 1)), s ^ a) for x, s in chart]
        built = []
        for x, s in chart:
            if collapse:
                d = (1 << r) ^ (1 << (r + s))
            else:
                d = (x << (r + 1)) ^ ((x.bit_count() & 1) << r)
            built.append((x ^ d, top + (s if collapse else 0)))
        A = {x for x, v in built}
        assert len(A) == 1 << r
        # The complete list of admissible labels at each anchor is a singleton.
        # At 31 the test reduces by translations in the syndrome kernel.
        sample = {}
        for x, v in built:
            sample.setdefault(v, x)
        if m == 4:
            test = built
        else:
            test = [(x, v) for v, x in sample.items()]
        for x, v in test:
            options = [
                t for t, g in enumerate(joins, 1) if all((x ^ a) in A for a in g)
            ]
            assert options == [v]
        fresh = {x ^ (1 << (v - 1)) for x, v in built}
        if collapse:
            assert fresh == {x | (1 << r) for x in range(1 << r)}
        else:
            assert all(y ^ x for x, y in zip(sorted(A), sorted(fresh), strict=True))
        if m == 4:

            def region(T):
                return set(T) | {x ^ (1 << (i - 1)) for x in T for i in names}

            assert region(fresh) <= region(A)
            assert len(region(fresh)) == (r + 2 if collapse else 2 * r + 2) << r
        old.append([len(A), len(test), len(sample), next(iter(sorted(fresh)))])
    return [m, sum(H), old]


def run():
    return {"seven": seven(), "long": [squares(4), squares(5)]}

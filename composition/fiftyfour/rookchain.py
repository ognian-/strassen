"""Check the alternating chain directly on all partition states."""

from collections import Counter

from ._hall import (
    arc_count,
    canonical,
    partition,
    rank,
    slots,
    spectrum,
    stir,
    to_rooks,
    update,
    words,
)


def exercise(m):
    W = slots(m)
    totals = Counter()
    reject = Counter()
    writes = Counter()
    joint = Counter()
    stars = Counter()
    for w in words(m + 1):
        R = to_rooks(w)
        k = max(w) + 1
        totals[k] += 1
        stars[k, arc_count(w)] += 1
        assert partition(R) == w
        assert all(rank(R, l, r) == len(set(w[l - 1 : r + 1])) - 1 for l, r in W)
        cells = {(l, r): rank(R, l, r) for l, r in W}
        if k == 1:
            continue
        F = tuple((i, x) for i, x in enumerate(R, 1) if x)
        for e in W:
            a = list(R)
            steps = update(a, e)
            if steps is None:
                assert not cells[e]
                reject[k] += 1
                continue
            assert cells[e] and max(partition(a)) == k - 2
            assert steps == sum(u != v for u, v in zip(a, R, strict=True))
            writes[steps] += 1
            if m <= 6:
                l, r = e
                assert all(
                    rank(a, x, y) == min(q, cells[min(l, x), max(r, y)] - 1)
                    for (x, y), q in cells.items()
                )
                if m <= 4:
                    assert tuple(a) == canonical(F + (e,), m)
            if m <= 5:
                for q in W:
                    b = list(a)
                    j = update(b, q)
                    d = list(R)
                    o = update(d, q)
                    z = update(d, e) if o else None
                    assert bool(j) == bool(z)
                    if j:
                        assert b == d
                        joint[(steps + j) - (o + z)] += 1
    for k in range(1, m + 2):
        assert totals[k] == stir(m + 1, k)
        assert tuple(stars[k, r] for r in range(m + 2 - k)) == spectrum(m, k)
    return {
        "m": m,
        "profiles": sum(totals.values()),
        "unused": sorted(stars.items()),
        "rejects": sorted(reject.items()),
        "writes": sorted(writes.items()),
        "interchange": sorted(joint.items()),
    }


def run(times, inputs):
    return [exercise(m) for m in range(1, 9)]

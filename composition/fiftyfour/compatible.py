"""Positive counts for site floors and the price of committing to them."""

from collections import Counter
from math import prod

from ..fortyseven.common import get
from . import _trees as tr


def hierarchy(n, splits):
    full = (1 << n) - 1
    family = {1 << j for j in range(n)} | {full} | (set(splits) - {0})
    children = {}
    for m in sorted(family):
        if m == full:
            continue
        parent = min((k for k in family if k != m and k & m == m), key=int.bit_count)
        children.setdefault(parent, []).append(m)
    if any(
        sum(kids) != m or any(k & h for j, k in enumerate(kids) for h in kids[:j])
        for m, kids in children.items()
    ):
        return None
    return children


def count(H):
    return 0 if H is None else prod(tr.volume(len(v)) for v in H.values())


def unpack(n, H, r):
    assert 0 <= r < count(H)
    parts = {1 << i: (1 << i,) for i in range(n)}
    for m, blocks in sorted(H.items()):
        r, k = divmod(r, tr.volume(len(blocks)))

        def subst(t, blocks=blocks):
            if len(t) == 1:
                return parts[blocks[t[0].bit_length() - 1]]
            return tr.pair(subst(t[1]), subst(t[2]))

        parts[m] = subst(tr.unrank(len(blocks), k))
    assert r == 0
    return parts[(1 << n) - 1]


def rank(H, t):
    names = {q[0]: q for q in tr.nodes(t)}
    r = 0
    for m, blocks in sorted(H.items(), reverse=True):
        ids = {v: 1 << j for j, v in enumerate(blocks)}

        def contract(v, ids=ids):
            if v[0] in ids:
                return (ids[v[0]],)
            return tr.pair(contract(v[1]), contract(v[2]))

        r = r * tr.volume(len(blocks)) + tr.rank(contract(names[m]))
    return r


def full(row):
    words = row["words"]
    n = len(words) - 1
    sites = [
        sum(1 << j for j, a in enumerate(col[:-1]) if a != col[-1])
        for col in zip(*words, strict=True)
    ]
    w = len(sites)
    cells = 1 << w
    measured = dict(row["floors"]["by_mask"])
    keep = []
    tests = 0
    full = cells - 1
    for subset in range(cells):
        H = hierarchy(n, [s for j, s in enumerate(sites) if subset >> j & 1])
        size = count(H)
        keep.append(size)
        assert size == sum(k for v, k in measured.items() if not v & subset)
        if size:
            for j in sorted({0, size // 2, size - 1}):
                t = unpack(n, H, j)
                assert rank(H, t) == j
                assert all(
                    x <= 1 for i, x in enumerate(tr.score(t, words)) if subset >> i & 1
                )
                tests += 1
    # Invert successful commitments to get *exact* violation sets.
    exact = [keep[full ^ i] for i in range(cells)]
    for j in range(w):
        for i in range(cells):
            if i >> j & 1:
                exact[i] -= exact[i ^ (1 << j)]
    assert {i: k for i, k in enumerate(exact) if k} == measured
    assert all(v.bit_count() == 2 for v in row["floors"]["blockers"])
    # Minimize number of released sites, then score every such tree if
    # the unconstrained minimum is not reached. Count all winners inside.
    release = min(v.bit_count() for v in measured)
    masks = [v for v in measured if v.bit_count() == release]
    histogram = Counter()
    opt_masks = Counter()
    for prices, k in row["support"]["prices"]:
        v = sum(1 << j for j, p in enumerate(prices) if p > 1)
        opt_masks[v] += k
    held = sum(opt_masks[v] for v in masks)
    selected = sum(measured[v] for v in masks)
    if not held or selected <= 200:
        # Distinct minimum releases give disjoint full classes.
        for v in sorted(masks):
            H = hierarchy(n, [s for j, s in enumerate(sites) if not v >> j & 1])
            assert count(H) == measured[v]
            for j in range(count(H)):
                t = unpack(n, H, j)
                costs = tr.score(t, words)
                assert sum(1 << u for u, p in enumerate(costs) if p > 1) == v
                histogram[sum(costs)] += 1
        assert histogram[row["stats"]["price"]] == held
    return {
        "key": row["key"],
        "rank_checks": tests,
        "compatible": sum(v > 0 for v in keep),
        "release": release,
        "cover_count": len(masks),
        "trees": selected,
        "surviving": held,
        "price": min(histogram) if histogram else row["stats"]["price"],
        "target_masks": sorted(opt_masks.items()),
        "scores": sorted(histogram.items()),
    }


def run(times, inputs):
    return [full(row) for row in get("centroid", inputs)]

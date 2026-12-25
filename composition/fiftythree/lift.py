"""All rank-three repairs of the 132 labelled retained lists."""

from collections import Counter
from functools import cache, reduce
from itertools import combinations
from operator import xor

from ..fiftytwo.split import decompose, normal, span, src
from .common import old, past


def add(xs):
    return reduce(xor, xs, 0)


def act(a, v):
    return add(x for i, x in enumerate(v) if a >> i & 1)


@cache
def bases(q):
    y, z = zip(*decompose(q), strict=True)
    assert len(y) == 3
    pairs = []
    for b in combinations(range(1, 8), 3):
        coords = {act(w, b): w for w in range(8)}
        if len(coords) != 8:
            continue
        d = tuple(
            sum(((coords[1 << i] >> j) & 1) << i for i in range(3)) for j in range(3)
        )
        terms = tuple(sorted((act(a, y), act(c, z)) for a, c in zip(b, d, strict=True)))
        assert add(src.outer(*t) for t in terms) == q
        pairs.append(terms)
    assert len(set(pairs)) == len(pairs) == 28
    return tuple(pairs)


def charge(t):
    return tuple(
        sum(u.bit_count() - 1 for u in column) for column in zip(*t, strict=True)
    )


def run(times, inputs):
    log = old("split")
    _, _, v, _, (_, _, T) = next(r for r in past(44, "lift") if r[:2] == [19, 0])
    target = src.tensor(T)
    m = v.bit_length() - 1
    goal = target[m]
    deleted = target.copy()
    deleted[m] = 0
    _, _, (_, left, right, Q) = log["proofs"][-1]
    L, R = span(left), span(right)

    def pi(y, z):
        return src.outer(normal(L, y), normal(R, z))

    assert add(pi(y, z) for y, z in decompose(goal)) == Q and len(decompose(Q)) == 3
    catalog = {}
    proof = {}
    counts = Counter()
    common = Counter()
    seen = set()
    stats = []
    for row, (tag, r, t, _) in enumerate(log["types"]):
        assert (
            r == 3 and src.tensor(t) == deleted and all(not pi(y, z) for _, y, z in t)
        )
        reps = {goal: 0}
        for i, (_, y, z) in enumerate(t):
            c = src.outer(y, z)
            reps.update({k ^ c: w | (1 << i) for k, w in reps.items()})
        assert len(reps) == 1 << 13
        key = frozenset(reps)
        if tag not in catalog:
            assert all(key != a[0] for a in catalog.values())
            catalog[tag] = (key, sorted(u for u in key if len(decompose(u)) == r))
        s, small = catalog[tag]
        assert s == key and len(small) == log["classes"][tag][0][1]
        low = None
        for q in small:
            w = reps[q]
            u = tuple((x | v * ((w >> i) & 1), y, z) for i, (x, y, z) in enumerate(t))
            for pairs in bases(q):
                cols = [pi(*a) for a in pairs]
                assert len(span(cols)) == 3 and add(cols) == Q
                U = u + tuple((v, y, z) for y, z in pairs)
                assert src.tensor(U) == target
                seen.add(tuple(sorted(U)))
                a = charge(U)
                common[tuple(sorted(cols))] += 1
                counts[sum(a)] += 1
                p = (sum(a), a, w.bit_count(), row, w, q, U)
                if low is None or p < low:
                    low = p
        stats.append([tag, len(small), *low[:3]])
        proof[tag] = min(proof.get(tag, low), low)
    assert len(seen) == counts.total()
    assert len(common) == 28 and len(set(common.values())) == 1
    return {
        "target": target,
        "deleted": v,
        "spaces": [proof[i] for i in sorted(proof)],
        "types": stats,
        "quotient": [left, right, Q, len(common), min(common.values())],
        "control": charge(T),
        "unique": len(seen),
        "costs": sorted(counts.items()),
    }

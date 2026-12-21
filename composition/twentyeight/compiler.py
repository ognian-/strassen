"""Transposed joint synthesis across a two-shear inverse."""

from collections import Counter
from functools import cache
from itertools import combinations_with_replacement, permutations, product

from ..twentyseven.compiler import blocks, make, p
from ..twentyseven.order import stalls
from .common import XXV, XXVI, get

units = {tuple(int(i == j) for j in range(6)) for i in range(6)}
steps = [(i, j, s) for i, j in permutations(range(6), 2) for s in [-1, 1]]


def combine(u, v, s):
    return p.orient(tuple(x + s * y for x, y in zip(u, v)))


def shear(t, r):
    i, j, s = t
    return r[:i] + (r[i] + s * r[j],) + r[i + 1 :]


def inverse(x, y):
    # Rows of (S_y S_x)^(-T), applied to the six output covectors.
    r = list(sorted(units, reverse=True))
    for i, j, s in (x, y):
        r[j] = tuple(a - s * b for a, b in zip(r[j], r[i]))
    return tuple(sorted({p.orient(t) for t in r} - units))


def close(have, need):
    left = need - have
    while left:
        ok = set()
        for u in left:
            if any(combine(u, v, e) in have for v in have for e in (1, -1)):
                ok.add(u)
        if not ok:
            break
        have = have | ok
        left -= ok
    return have


@cache
def reach(rows, inv, budget):
    need = set(rows) | set(inv)
    if len(need) > budget:
        return -1, None
    possible = close(units, need)
    if possible >= need:
        return len(need), None
    if len(need) == budget:
        return -2, None
    assert len(need) == budget - 1
    # Until the first non-target operation every operand is in possible.
    extra = {
        combine(u, v, e)
        for u, v in combinations_with_replacement(possible, 2)
        for e in (-1, 1)
        if e == 1 or u != v
    }
    for r in sorted(extra - possible):
        if close(possible | {r}, need) >= need:
            return budget, r
    return -3, None


def run(times, inputs):
    panel = get("compiler", XXV)
    lib = list(blocks())
    classes = Counter()
    for pos, *_ in get("order", XXVI):
        row = panel["records"][pos]
        base, slots = make(lib, row)
        ids = list(p.indices(row[0]))
        allrows = tuple(
            sorted({p.orient(tuple(w[i] for i in ids)) for w in slots.values()})
        )
        s = next(i for i, t in enumerate(base["ops"]) if t[0] == "*")
        classes[allrows, row[7] - s - len(slots) + 6] += 1
    old = Counter()
    groups = Counter()
    for (allrows, b), count in classes.items():
        rows = tuple(sorted(set(allrows) - units))
        groups[rows, b] += count
        for x in steps:
            support = tuple(sorted({p.orient(shear(x, r)) for r in allrows} - units))
            if len(support) + 1 <= b:
                assert len(stalls(support)) == 1 and len(support) + 1 == b
                old[1] += count
            else:
                old[0] += count
    assert [old[0], old[1]] == [132480, 23040]
    inverse_groups = Counter(inverse(x, y) for x, y in product(steps, repeat=2))
    hist = Counter()
    witnesses = {}
    for (rows, b), count in groups.items():
        assert reach(rows, (), b)[0] == b
        for inv, multiplicity in inverse_groups.items():
            value, extra = reach(rows, inv, b)
            tag = b, len(inv), len(set(inv) & set(rows)), value, int(extra is not None)
            hist[tag] += count * multiplicity
            witnesses.setdefault(tag, [rows, inv, extra])
    assert sum(hist.values()) == 2592 * 3600
    return dict(
        control=old,
        classes=len(groups),
        cuts=len(inverse_groups),
        hist=sorted(hist.items()),
        examples=sorted(witnesses.items()),
    )

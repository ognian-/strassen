"""First erasure in the simultaneous eight-dimensional residual panel."""

from itertools import combinations

from ..fiftythree._duals import EXTRA, WEIGHTS
from ..fiftytwo.banks import bits, family
from .common import old

TABLE = old("normals")
P, LIST, GROUPS = family()
MASKS = {**dict(enumerate(LIST)), **EXTRA}
ALL = (1 << len(P)) - 1
STOP = 1 << len(P)


def mask(rows):
    return sum(1 << x for x in rows)


def sums(B):
    return sum(P[x] for x in bits(B))


def feasible(B, q, normals):
    return all((B & t).bit_count() >= q for t in normals)


def replacements(B, q, normals):
    # For each erased row intersect the hits of *all* tight directions.
    req = {}
    for M in normals:
        h = B & M
        if h.bit_count() < q:
            return None
        if h.bit_count() == q:
            for j in bits(h):
                req[j] = req.get(j, ALL) & M
    return {i: (req[i] & (ALL ^ B)) | (1 << i) if i in req else STOP for i in bits(B)}


def quote(B, options, fresh):
    if options is None:
        return None
    worst = 0
    for i, t in options.items():
        if t == STOP:
            continue
        if fresh:
            t &= ~(1 << i)
        if not t:
            return None
        worst = max(worst, P[(t & -t).bit_length() - 1])
    return worst + sums(B)


def near(q, slack):
    # On a q-hit bank, each adjusted load certificate bounds the sum
    # of adjusted costs. Enumerate exactly that sorted prefix region.
    _, w, price = TABLE["prices"][q - 1]
    weights = WEIGHTS.get(q, {})
    row = sorted(
        (2 * p - sum(a * ((MASKS[i] >> j) & 1) for i, a in weights.items()), j)
        for j, p in enumerate(P)
    )
    pref = [0]
    for v, _ in row:
        pref.append(pref[-1] + v)

    def extend(B, spent, left, start, n):
        if not n:
            if spent <= price + slack:
                yield B
            return
        for k in range(start, len(P) + 1 - n):
            if pref[k + n] - pref[k] > left:
                break
            v, j = row[k]
            yield from extend(B | (1 << j), spent + P[j], left - v, k + 1, n - 1)

    yield from extend(0, 0, 2 * (price + slack) - q * sum(weights.values()), 0, w)


def triangle(ns, cap):
    # At 11 and 14 rows the triangle and the two disjoint masks exhaust
    # every slot. Sort partial choices, reserving later groups' minima.
    lists = [
        sorted((sum(P[j] for j in row), mask(row)) for row in combinations(g, n))
        for g, n in zip(GROUPS, ns, strict=True)
    ]
    prices = [v[0][0] for v in lists]

    def walk(k, s, B):
        if k == len(lists):
            yield B
            return
        for z, b in lists[k]:
            if z > s + prices[k]:
                break
            yield from walk(k + 1, s + prices[k] - z, B | b)

    yield from walk(0, cap - sum(prices), 0)

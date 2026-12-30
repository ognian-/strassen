"""Early slice certificates and the eight-parent controller."""

from collections import Counter
from functools import cache
from itertools import product

from ._triangle import box, decode, eligible, enumerate_sets, labels, nonzero, sat_offer

# Discovered by putting a cardinality cap on each parent's private obligations.
W55 = """
abdabdabd abdabfabe abeabeabf abfabdabe abfabfabd
abdabdcdf abdabebcd abeabeacd abeabfcde abfabdcde
abfabfcdf abdcdeabe abdcdfabd abeacdabf abebcdabf
abfcdeabd abfcdfabe abeacdcde abebcdacd abecdecde
abecdfcdf abfbcdcde abfcdecdf abfcdfbcd abfcdfcdf
acdabdabf bcdabfabf cdeabdabd cdeabeabe cdfabeabd
cdfabfabe acdabfbcd acdabfcdf bcdabdacd bcdabebcd
cdeabdcde cdeabfcdf cdfabecde cdfabecdf acdbcdabe
bcdacdabf bcdcdeabf cdecdeabe cdecdfabd cdfacdabf
cdfcdeabf cdfcdfabd acdcdecdf acdcdfcde bcdacdcdf
bcdbcdbcd cdecdecdf cdecdfcde cdfacdcdf cdfbcdbcd
"""


@cache
def private(rest, options):
    if not rest:
        return 0
    j = next(nonzero(rest))
    return 1 + min(private(rest & ~x, options) for x in options if x >> j & 1)


def demands(cols):
    parents = list(zip(*cols, strict=True))
    result = []
    for p in parents:
        s = box(p)
        for q in parents:
            if q != p:
                s &= ~box(q)
        leaves = [box(r) & s for r in product(*(eligible[x] for x in p))]
        keys = []
        for a in sorted(set(leaves), key=lambda z: (-z.bit_count(), z)):
            if a and all(a & ~b for b in keys):
                keys.append(a)
        result.append([s.bit_count(), private(s, tuple(keys))])
        private.cache_clear()
    return result


def reveal(words):
    return [[[labels(x) for x in v] for v in row] for row in words]


def run(times, inputs):
    records = []
    for k, n, cap in ((2, 4, 15), (2, 5, 13), (3, 8, 55)):
        controllers, stats = enumerate_sets(k, n)
        rows = []
        proof = None
        for cols in controllers:
            bills = demands(cols)
            cost = sum(v for _, v in bills)
            if cost < cap:
                assert sat_offer(cols, cap - 1) is None
            if k == 2 and proof is None and cost <= cap:
                proof = sat_offer(cols, cap)
            rows.append([cols, cost, bills])
        if n == 8:
            proof = []
            for row in W55.split():
                q = tuple(decode(row[i : i + 3]) for i in range(0, 9, 3))
                p = tuple(next(w for w in (3, 12) if w & x == w) for x in q)
                proof.append((p, q))
        assert len(proof) == cap and len({p for p, q in proof}) == n
        union = 0
        for p, q in proof:
            union |= box(q)
            assert all(y in eligible[x] for x, y in zip(p, q, strict=True))
        assert union.bit_count() == 9**k
        histogram = Counter(row[1] for row in rows)
        records.append(
            {
                "parents": n,
                "leaves": cap,
                "counts": stats,
                "private": sorted(histogram.items()),
                "paths": reveal(proof),
                "classes": rows,
            }
        )
    return records

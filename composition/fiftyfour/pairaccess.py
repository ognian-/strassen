"""Where does changing a mark or permuting the same marks affect an additive state?"""

from collections import Counter, defaultdict
from functools import cache
from math import comb

from ..fiftythree._priority import assemble, prices
from ._prioritysets import VARIANTS, catalog, project


def indicator(tests):
    # The nonempty support S gives [S subset U] * [S subset V] = [S subset U&V].
    # Each test consists of an allowed support and disjoint excluded subcases.
    z = {}
    for test in sorted(tests):
        U, *exceptions = test
        part = {U: 1, **{v: -1 for v in exceptions if v}}
        out = Counter(z)
        out.update(part)
        for t, b in part.items():
            for s, a in z.items():
                if s & t:
                    out[s & t] -= b * a
        z = {k: w for k, w in out.items() if w}
    return tuple(sorted(z.items()))


def criteria(clauses, letters, width, subset):
    change = set()
    swap = set()
    allmarks = sum(1 << j for j in subset)
    for mask in clauses:
        by = defaultdict(int)
        for k in range(54):
            allowed = sum(
                1 << j for j in subset if not mask >> letters[width * k + j] & 1
            )
            if allowed:
                by[allowed] |= 1 << k
        U = sum(by.values())
        if not U:
            continue
        uniform = by.get(allmarks, 0)
        if uniform != U:
            change.add((U, uniform))
        if len(by) > 1:
            swap.add((U, *sorted(by.values())))
    return [(len(tests), indicator(tests)) for tests in (change, swap)]


@cache
def bill(mask):
    sig = assemble()[-1]
    choices = [i for i, h in enumerate(sig) if mask >> h & 1]
    p = [1]
    d, n, g, h = 0, 1, 1, 1
    for row in prices()[0]:
        counts = Counter(row[i][0] for i in choices)
        a = [0] * (len(p) + 10)
        for j, t in enumerate(p):
            for r, b in counts.items():
                a[j + r] += t * b
        p = a
        x = min(counts)
        w = sum(row[i][1] for i in choices if row[i][0] == x)
        d += x
        n *= counts[x]
        g *= w
        h *= w * comb(d, x)
    assert sum(p) == len(choices) ** 9 and p[d] == n
    return len(choices), p, d, n, g, h


def report(terms):
    powers = Counter()
    poly = [0] * 91
    for mask, w in terms:
        a, p, *_ = bill(mask)
        powers[a] += w
        for j, x in enumerate(p):
            poly[j] += x * w
    assert min(poly) >= 0
    assert sum(poly) == sum(a**9 * w for a, w in powers.items())
    # Check below that no term starts before the first nonzero global
    # coefficient. All three multiplicities then use per-slot minima.
    d = next((j for j, x in enumerate(poly) if x), None)
    result = {
        "powers": sorted((a, b) for a, b in powers.items() if b),
        "total": sum(poly),
        "prices": poly,
    }
    if d is None:
        return result
    assert all(bill(mask)[2] >= d for mask, w in terms)
    b = [
        sum(w * bill(mask)[j] for mask, w in terms if bill(mask)[2] == d)
        for j in (3, 4, 5)
    ]
    assert b[0] == poly[d]
    return {**result, "first": [d, *b]}


def run(times, inputs):
    data = catalog(inputs)
    results = {}
    for mode in VARIANTS:
        _, clauses, letters, _, _ = project(data, mode)
        k = len(VARIANTS[mode])
        full = criteria(clauses, letters, k, range(k))
        if k >= 18:
            reduced = criteria(clauses, letters, k, (0, 17))
            assert [v for n, v in reduced] == [v for n, v in full]
            if mode == "mid":
                master = full
            else:
                assert full == master
                continue
        row = {}
        for label, (n, terms) in zip(("change", "permute"), full, strict=True):
            row[label] = {"tests": n, "terms": terms, **report(terms)}
        results[mode] = row
    bill.cache_clear()
    return results

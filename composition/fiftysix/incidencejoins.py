"""A common point shared by several additive return tests."""

from collections import Counter
from itertools import combinations, product
from math import comb, factorial
from time import perf_counter

from .returnlayers import plus, polygons


def union_profile():
    # Build the issue set independently from the cycle geometry by
    # subset search on an incidence matrix over the field of two elements.
    links = list(combinations(range(5), 2))
    cycles = []
    for mask in range(1, 1 << 10):
        boundary = 0
        for i, (a, b) in enumerate(links):
            if mask >> i & 1:
                boundary ^= (1 << a) | (1 << b)
        if not boundary and not any(s & mask == s for s in cycles):
            cycles.append(mask)
    coeff = Counter()
    for c in cycles:
        for s, w in list(coeff.items()):
            coeff[s | c] -= w
        coeff[c] += 1
    counts = [
        sum(
            w * comb(10 - m.bit_count(), k - m.bit_count())
            for m, w in coeff.items()
            if m.bit_count() <= k
        )
        for k in range(11)
    ]
    test = Counter()
    for m in range(1 << 10):
        fail = any(s & m == s for s in cycles)
        assert sum(w for s, w in coeff.items() if s & m == s) == int(fail)
        test[m.bit_count()] += fail
    assert counts == [test[i] for i in range(11)]
    return {"by_size": counts, "minimal": len(cycles), "top": coeff[1023]}


def proper(q, k):
    # Restricted growth strings classify unmarked equality patterns.
    if not k:
        return [()]
    return [
        s + (j,)
        for s in proper(q, k - 1)
        for j in range(min(q, 2 + max(s, default=-1)))
    ]


def equality_test():
    records = []
    for p in (3, 5, 7, 11):
        q = p - 1
        data = []
        for k in range(1, 6):
            patterns = proper(q, k)
            mem = sum(factorial(q) // factorial(q - 1 - max(s)) for s in patterns)
            assert mem == q**k
            classes = {
                tuple(s[i] == s[j] for i, j in combinations(range(k), 2))
                for s in patterns
            }
            assert len(classes) == len(patterns)
            data.append([k, len(classes), mem])
        records.append([p, data])
    return records


def gadgets(e):
    results = []
    for p in (3, 5):
        labels = sorted(e[p])
        relations = [(x, y) for x in labels for y in labels if (x - y) % 1 in e[p]]
        assert len(relations) == (p - 1) * (p - 2)
        assert {x for x, y in relations} == {y for x, y in relations} == e[p]
        pairs = list(combinations(range(p), 2))
        branches = Counter()
        for w in product(labels, repeat=p):
            misses = tuple(
                t for t, (i, j) in enumerate(pairs) if (w[i] - w[j]) % 1 not in e[p]
            )
            if len(misses) <= 1:
                branches[misses] += 1
        assert branches[()] == 0 and all(
            branches[(i,)] == factorial(p - 1) for i in range(len(pairs))
        )
        results.append(
            [p, len(relations), len(pairs), [branches[(i,)] for i in range(len(pairs))]]
        )
    return results


def primitive():
    # Steps in units of one thirtieth, using a directed 6,10,15 witness.
    slots = ((5, 25), (3, 9), (22, 4))
    table = []
    for w in product(range(2), repeat=3):
        m = sum(1 << (2 * i + v) for i, v in enumerate(w))
        signed = (-1) ** sum(w)
        entries = [a[i] for a, i in zip(slots, w)]
        table.append((m, signed, int(sum(entries) % 30 == 0)))
    for k in range(3):
        for sites in combinations(range(6), k):
            mask = sum(1 << s for s in sites)
            assert sum(a for m, a, _ in table if m & mask == mask) == 0
    for bit in range(1 << 6):
        if bit.bit_count() == 2:
            assert sum(a for m, a, _ in table if bit & m == bit) == 0
    return {
        "slots": slots,
        "table": table,
        "projection": sum(a * t for _, a, t in table),
    }


def erasures():
    R, E = polygons(32)
    rows = []
    for i, j in ((1, 4), (1, 8), (2, 32), (3, 27), (1, 30)):
        interior = [k for k in R if R[i] < R[k] < R[j]]
        assert all(plus(E[k], R[i]) <= R[j] for k in interior)
        cuts = 0
        for k in range(len(interior) + 1):
            for gone in combinations(interior, k):
                if not any(R[i] < R[t] < R[j] for t in R if t not in gone):
                    cuts += 1
                    assert k == len(interior)
        assert cuts == 1
        rows.append([i, j, interior])
    return rows


def run(times, inputs):
    started = perf_counter()
    _, E = polygons(15)
    profile = union_profile()
    P = primitive()
    assert all(
        set(row) <= {int(30 * x) for x in E[n]}
        for n, row in zip((6, 10, 15), P["slots"])
    )
    assert P["projection"] == 1
    times["inclusion"] = perf_counter() - started
    return {
        "union": profile,
        "primitive": P,
        "gadgets": gadgets(E),
        "equality": equality_test(),
        "erasure": erasures(),
    }

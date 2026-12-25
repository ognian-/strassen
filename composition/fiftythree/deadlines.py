"""Two deadlines, paid recourse and partial disclosure on physical matchings."""

from collections import Counter
from itertools import combinations, product

from ..fortyeight.transport import run as match
from .common import cover


def frontier(rows):
    return {
        f: w
        for f, w in rows.items()
        if not any(g != f and all(x <= y for x, y in zip(g, f)) for g in rows)
    }


def requirements(rows):
    def norm(a):
        return min(a, a ^ 11)

    result = []
    for *_, s, t in rows:
        supply = Counter(map(norm, s))
        need = Counter(map(norm, t)) - supply
        demand = [i for i, v in enumerate(t) if norm(v) in need]
        assert len(demand) == sum(need.values())
        result.append(demand)
    return result


def two(groups, F, B, a, b, n):
    # For every possible second promise and last replacement cap find the
    # smallest menu covering that cell, allowing an arbitrary disclosed bit.
    def last(cell, Q):
        L = []
        for t in range(b + 1):
            M = cover([{R for R in F[i] if len(set(Q) - set(R)) <= t} for i in cell])
            if M and (not L or len(M) < len(L[-1][1])):
                L.append((t, M))
        return L

    menu = [[(Q, last(cell, Q)) for Q in B[b]] for cell in groups]
    merged = {}
    hist = Counter()
    example = {}
    for P in B[a]:
        tables = []
        for C in menu:
            one = {}
            for Q, L in C:
                r = len(set(P) - set(Q))
                for t, M in L:
                    one.setdefault((r, t, r + t, (len(M) - 1).bit_length()), (Q, M))
            tables.append(frontier(one))
        opts = {}
        for path in product(*(T.items() for T in tables)):
            v = tuple(map(max, zip(*(k for k, _ in path))))
            opts.setdefault(v, (P, [z for _, z in path]))
        filt = frontier(opts)
        cls = tuple(sorted(filt))
        hist[cls] += 1
        example.setdefault(cls, P)
        for k, w in filt.items():
            merged.setdefault(k, w)
    return [
        [a, b, n],
        sorted(frontier(merged).items()),
        [[k, hist[k], example[k]] for k in sorted(hist)],
    ]


def run(times, inputs):
    rows = match(times, inputs, True)["rows"]
    D = requirements(rows)
    B = [list(combinations(range(15), a)) for a in range(4)]
    counts = []
    out = []
    for n in range(1, 4):
        F = [{p for p in B[n] if set(r) <= set(p)} for r in D]
        counts.append(list(map(len, F)))
        if n == 3:
            common = sorted(set.intersection(*F))
            assert common == [(2, 4, 5)]
        if n != 2:
            continue
        for obs in [None, 0, 1, "xor"]:
            cells = {}
            for i, r in enumerate(rows):
                k = (
                    0
                    if obs is None
                    else i // 2 ^ (i % 2)
                    if obs == "xor"
                    else tuple(r[4 + obs])
                )
                cells.setdefault(k, []).append(i)
            groups = list(cells.values())
            out.append(
                [
                    obs,
                    groups,
                    [two(groups, F, B, a, b, n) for a in range(3) for b in range(3)],
                ]
            )
    return {"obligations": D, "counts": counts, "common": common, "branches": out}

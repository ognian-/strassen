"""Exact controls for the Campaign XXIV assessment of Eto's ATG preprint.

Run with python -B -m composition.eto_pilot. All group weights range over Q
in the impossibility check. No bound on a coefficient enters the proof.
"""

import json
from collections import Counter
from itertools import combinations, product
from math import gcd, lcm

from . import label_pilot as labels
from .campaign6 import report_json
from .campaign23 import ARCHIVE
from .geometry import indices


def walsh(x, y):
    return 1 - 2 * ((x & y).bit_count() % 2)


def reduce_rows(rows):
    """Integer elimination over Q. Store pivot columns in insertion order."""
    out = []
    for row in rows:
        v = list(row)
        for j, w in out:
            if v[j]:
                v = [x * w[j] - y * v[j] for x, y in zip(v, w, strict=True)]
        if any(v):
            pivot = next(i for i, x in enumerate(v) if x)
            scale = gcd(*v)
            out.append((pivot, [x // scale for x in v]))
    return out


def kernel(rows, n):
    pivots = reduce_rows(rows)
    for k in sorted(set(range(n)) - {j for j, _ in pivots}):
        v = [int(i == k) for i in range(n)]
        for j, w in reversed(pivots):
            value = sum(x * y for x, y in zip(v, w, strict=True))
            v = [x * w[j] for x in v]
            v[j] = -value
        assert v[k] and all(
            sum(x * y for x, y in zip(v, t, strict=True)) == 0 for t in rows
        )
        yield v


def partitions(size, blocks):
    """Unordered partitions of all addresses. Unused rows get weight zero."""
    if size == 0:
        if blocks == 0:
            yield ()
        return
    if blocks < 1 or blocks > size:
        return
    bit = 1 << (size - 1)
    for g in partitions(size - 1, blocks - 1):
        yield (*g, bit)
    for g in partitions(size - 1, blocks):
        for j in range(len(g)):
            yield g[:j] + (g[j] | bit,) + g[j + 1 :]


def singleton_test(cols):
    """Can three disjoint row groups agree on four singleton columns?"""
    rows = [[walsh(x, y) for y in cols] for x in range(8)]
    duals = [list(kernel([rows[i] for i in indices(m)], 4)) for m in range(256)]
    histogram = Counter()
    for groups in partitions(8, 3):
        constraints = [a for g in groups for a in duals[g]]
        common = list(kernel(constraints, 4))
        active = sum(any(row[j] for row in common) for j in range(4))
        histogram[active] += 1
    assert sum(histogram.values()) == 966 and not histogram[4]
    return dict(columns=cols, support=sorted(histogram.items()))


def cross_check_45():
    """Enumerate the two singleton column cases after normalizing to 0,1."""
    # Unlike a full partition, each unused negative row goes to a discard bin.
    plus = [0, 2, 4, 6]
    minus = [1, 3, 5, 7]
    counts = Counter()
    for allocation in product(range(5), repeat=4):
        groups = [
            [x] + [y for y, k in zip(minus, allocation) if k == i]
            for i, x in enumerate(plus)
        ]
        single = [g[0] for g in groups if len(g) == 1]
        if all(len(g) == 2 for g in groups):
            # For t != +/-1 the total row is constant on each half.
            for j in range(2, 8):
                assert all(
                    sum(walsh(x, j) for x in half) == 0 for half in [plus, minus]
                )
            counts["balanced"] += 1
        if any(len(g) == 2 for g in groups):
            continue
        allowed = [j for j in range(8) if len({walsh(x, j) for x in single}) == 1]
        if len(allowed) < 4:
            counts["too_few_small_columns"] += 1
            continue
        # Four eligible columns must all be singletons. Sum the normalized
        # singleton equations. They vanish on a remaining row group.
        assert len(single) == 2 and len(allowed) == 4
        x0 = single[0]
        assert all(
            sum(walsh(x0 ^ x, y) for y in allowed) == 0
            for x in range(8)
            if x not in single
        )
        counts["forced_zero"] += 1
    return dict(counts)


def four_copies():
    """Audit the singleton sets and the triple obstruction in order sixteen."""
    counts = []
    for k in (4, 6, 7):
        types = Counter()
        for s in combinations(range(16), k):
            sums = {u ^ v for u, v in combinations(s, 2)}
            if len(sums) < k * (k - 1) // 2:
                types["plane"] += 1
                continue
            span = {0}
            for d in sums:
                span |= {w ^ d for w in span}
            assert len(span) == (8 if k == 4 else 16)
            types["free"] += 1
        counts.append([k, types["plane"], types["free"]])

    # Normalize a singleton row to 0 and restrict to five affinely
    # independent singleton columns. A viable triple has two + and one -.
    triples = Counter()
    for x, y, z in combinations(range(1, 16), 3):
        for neg in (x, y, z):
            f = [
                sum((-1 if i == neg else 1) * walsh(i, j) for i in (x, y, z))
                for j in range(16)
            ]
            if all(f[j] == 1 for j in (0, 1, 2, 4, 8)):
                assert set(f) == {1, -3}
                triples[f.count(-3)] += 1
    return dict(column_sets=counts, triple_exceptions=sorted(triples.items()))


def cut_price():
    """Cubed normalized Crofton masses for two wires and their direct sum."""
    first = [(i, i, 0) for i in range(2)]
    second = [(0, i, i) for i in range(2)]
    direct = first + [(i + 2, j + 2, k + 1) for i, j, k in second]

    def ranks(support):
        answer = []
        for i in range(3):
            cols = sorted({(x[i - 2], x[i - 1]) for x in support})
            m = [
                [
                    int(any(x[i] == j and (x[i - 2], x[i - 1]) == c for x in support))
                    for c in cols
                ]
                for j in sorted({x[i] for x in support})
            ]
            answer.append(len(reduce_rows(m)))
        return answer

    return list(map(ranks, [first, second, direct]))


def extract(c, left, right, factor):
    """Validate all coefficients via sparse local maps, including zero outputs."""
    entries = Counter()
    for x, (a, p) in enumerate(left):
        for y, (b, q) in enumerate(right):
            entries[a, a, b, b] += p * q * c[x][y]
    r = 1 + max(a for a, p in left)
    s = 1 + max(b for b, q in right)
    for a, d, b, e in product(range(r), range(r), range(s), range(s)):
        assert entries[a, d, b, e] == factor * int(a == d and b == e)
    return dict(rows=left, columns=right, target=[r, s], multiplier=factor)


def controls():
    h = [[walsh(x, y) for y in range(8)] for x in range(8)]
    # Select row zero in one bit. In the other two bits merge 1,2,3
    # with coefficients 1,1,-1. Keep columns with low bits 0,1,2.
    a = [(int(x != 0), [1, 1, 1, -1, 0, 0, 0, 0][x]) for x in range(8)]
    b = [(3 * (y // 4) + y % 4, 1) if y % 4 != 3 else (0, 0) for y in range(8)]
    small = extract(h, a, b, 1)
    # Eto, Theorem C.4 at kappa=3, with both sides cleared integrally.
    c = [[3 ** (3 - (x | y).bit_count()) for y in range(8)] for x in range(8)]
    a = list(zip([0, 0, 0, 1, 0, 2, 3, 0], [-1, 2, 2, 11, 2, 11, 11, 6]))
    b = list(zip([0, 1, 2, 3, 3, 2, 1, 4], [4, 3, 3, 3, 3, 3, 3, 12]))
    return dict(signs=small, generic=extract(c, a, b, 132))


def phase():
    d = json.loads((ARCHIVE / "faces.json").read_text())["harmonic"]["demo"]
    (f, a, b), (g, c, e) = d["modes"]
    assert a - b == e - c and a - b and f != g
    counts = Counter()
    differences = Counter()
    for m in range(1 << len(d["slots"])):
        x, y = walsh(f, m), walsh(g, m)
        counts[x, y] += 1
        delta, rem = divmod((a - b) * x + (c - e) * y, 1 << len(d["slots"]))
        assert not rem
        differences[delta] += 1
    signs = sorted(counts)
    corners = [[(2 + s * x) * (2 + t * y) for x, y in signs] for s, t in signs]
    bank = [[9 // w for w in row] for row in corners]
    assert all(v * w == 9 for a, b in zip(bank, corners) for v, w in zip(a, b))
    agree = [j for j, (x, y) in enumerate(signs) if x == y]
    ranks = [
        len(reduce_rows([[r[j] for j in keep] for r in bank]))
        for keep in [range(4), agree]
    ]
    return dict(
        modes=[f, g],
        counts=sorted(counts.items()),
        differences=sorted(differences.items()),
        bank=bank,
        ranks=ranks,
    )


def reciprocal():
    a = labels.matrix(labels.KEYS)
    d = [[6 // v for v in row] for row in a]
    j = labels.POINTS.index((6, 0, 0))
    assert all(x == -1 for x in a[j])
    shift = [286 * v - sum(col) for v, col in zip(d[j], zip(*d))]
    assert set(shift) == {-1}
    for r, s in zip(a, d, strict=True):
        assert all(
            u * v == 6 and v == u + 5 * x and u == v - 5 * z
            for u, v, x, z in zip(r, s, a[j], shift, strict=True)
        )
    profiles = [labels.filtration(x)[0] for x in [a, d]]
    assert profiles[0] == profiles[1]
    return dict(
        shape=[len(a), len(a[0])],
        omitted_row=j,
        multiplier=6,
        profiles=profiles,
        unit_wire=sum(profiles[1]),
        values=sorted({u for v in d for u in v}),
    )


def clocks():
    raw = [[1 + i * j for j in range(7)] for i in range(7)]
    m = lcm(*(x for row in raw for x in row))
    inv = [[m // v for v in row] for row in raw]
    return dict(
        size=7,
        denominator=m,
        one=1,
        linear=len(reduce_rows(inv)),
        reciprocal=len(reduce_rows(raw)),
    )


def crt():
    x = [[2, 0], [0, 3]]
    shared = [[8, 6], [12, 9]]
    diagonal = [[8, 0], [0, 9]]
    assert all(
        (u - v) % 6 == 0
        for w in [shared, diagonal]
        for r, s in zip(x, w)
        for u, v in zip(r, s)
    )
    return dict(
        local=[[[0, 0], [0, 3]], [[2, 0], [0, 0]]],
        shared=shared,
        diagonal=diagonal,
        ranks=[len(reduce_rows(t)) for t in (shared, diagonal)],
    )


def run():
    return dict(
        balanced=cross_check_45(),
        four=four_copies(),
        crofton=cut_price(),
        singleton=[singleton_test(s) for s in [[0, 1, 2, 3], [0, 1, 2, 4]]],
        maps=controls(),
        theory150=reciprocal(),
        corners=phase(),
        rational_grid=clocks(),
        composite=crt(),
    )


if __name__ == "__main__":
    print(report_json(run()))

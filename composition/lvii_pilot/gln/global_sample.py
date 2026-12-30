"""Finite sample arithmetic for tagged isobaric sums.

Represent all root-of-unity labels by exponents modulo one common order.
A product adds exponents. A reading preserves every multiplicity. Neither
the global existence of characters nor general transfer is simulated here.
"""

from collections import Counter
from itertools import product
from math import comb, lcm, prod

from sympy import nextprime


def cells(left, right, order):
    """Products of lists indexed by actual siblings."""
    return {
        (i, j): sorted((x + y) % order for x, y in product(xs, ys))
        for i, xs in enumerate(left)
        for j, ys in enumerate(right)
    }


def marks(u, v, order):
    return {(i, j): (x + y) % order for i, x in enumerate(u) for j, y in enumerate(v)}


def read(array, row, order):
    assert set(array) == set(row)
    return sorted((z + row[key]) % order for key, xs in array.items() for z in xs)


def fixed(d, a, b):
    order = lcm(37, 41, 43, 47, d)
    u, v, s, t = [
        [order // q * ((j * i * i + i + 7 * j) % q) for i in range(d)]
        for j, q in enumerate([37, 41, 43, 47], 1)
    ]
    step = order // d
    x = [[(step * i - u[i]) % order] * a for i in range(d)]
    y = [[(step * i - t[i]) % order] * b for i in range(d)]
    w = [[(z + step) % order for z in ys] for ys in y]
    A = cells(x, y, order)
    B = cells(x, w, order)
    first, second = marks(u, v, order), marks(s, t, order)
    for row in (first, second):
        assert read(A, row, order) == read(B, row, order)
        assert len(read(A, row, order)) == d * d * a * b
    assert all(A[i, i] != B[i, i] for i in range(d))
    return {
        "d": d,
        "ranks": [a, b],
        "order": order,
        "distinct_observed": [len(set(read(A, row, order))) for row in (first, second)],
        "changed": d,
    }


def code(d, ordered):
    return (
        (list(range(d)), [d * i for i in range(d)])
        if ordered
        else ([(1 << i) - 1 for i in range(d)],) * 2
    )


def classify(first, row, order):
    """Only the first reading and the known phase classes are available."""
    by_value = {}
    for c in sorted(set(row.values())):
        for x in sorted(set(first)):
            hit = (c + x) % order
            if hit in by_value:
                return None
            by_value[hit] = c
    return by_value


def decode(by_value, second, order):
    recovered = {}
    for z in second:
        c = by_value[z]
        recovered.setdefault(c, []).append((z - c) % order)
    return {c: sorted(xs) for c, xs in recovered.items()}


def boundary(d, a, b, fibres, ordered):
    """First reading chosen to defeat every choice except the last."""
    A, B = d * a, d * b
    m = A + B - 2
    n = m * fibres + 1
    u, v = code(d, ordered)
    bound = max(max(u) + max(v), comb(m, A - 1))
    qs = []
    for _ in range(n):
        qs.append(int(nextprime(qs[-1] if qs else bound)))
    order = prod(qs)
    rows = [
        marks([x * (order // q) for x in u], [y * (order // q) for y in v], order)
        for q in qs
    ]
    for row in rows:
        counts = Counter(row.values())
        assert len(counts) == (d * d if ordered else d * (d + 1) // 2)
        assert all(counts[row[i, i]] == 1 for i in range(d))
    witness = []
    bad = set()
    recovered = 0
    for v0 in range(fibres):
        block = list(range(m * v0, m * (v0 + 1)))
        ratios = [(rows[i][0, 0] - rows[i][1, 0]) % order for i in block]
        x = [0] + ratios[: A - 1]
        y = [0] + ratios[A - 1 :]
        data = cells(
            [x[i : i + a] for i in range(0, A, a)],
            [y[i : i + b] for i in range(0, B, b)],
            order,
        )
        first = sorted((r + t) % order for r, t in product(x, y))
        assert first == read(data, dict.fromkeys(data, 0), order)
        failures = []
        for j, row in enumerate(rows):
            by_value = classify(first, row, order)
            if by_value is None:
                failures.append(j)
                bad.add(j)
        assert failures == block
        row = rows[-1]
        by_value = classify(first, row, order)
        output = decode(by_value, read(data, row, order), order)
        for key, xs in data.items():
            if ordered or key[0] == key[1]:
                assert xs == output[row[key]]
                recovered += 1
        witness.append(
            {"x": x, "y": y, "failed": failures, "first_labels": len(set(first))}
        )
    assert sorted(bad) == list(range(n - 1))
    return {
        "d": d,
        "ranks": [a, b],
        "ordered": ordered,
        "mandatory_options": n,
        "orders": qs,
        "order": order,
        "fibres": witness,
        "recovered_cells": recovered,
    }


def run():
    return {
        "meaning": "labels are exponents of a common primitive root, indices begin at zero",
        "two_fixed": [
            fixed(d, a, b) for d in range(2, 13) for a, b in [(1, 1), (1, 3), (3, 2)]
        ],
        "menus": [
            boundary(d, a, b, s, ordered)
            for d, a, b, s in [(3, 1, 1, 2), (2, 1, 1, 1), (3, 1, 2, 1), (4, 1, 1, 1)]
            for ordered in [True, False]
        ],
    }

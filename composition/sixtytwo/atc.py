"""Arithmetic tensor curve assessment. Small local controls, independent of global claims."""

from fractions import Fraction as Q
from itertools import product
from math import comb

from ._write import emit


def kernel(n, r):
    return [
        [sum(r ** (i + j - 2 * a) for a in range(min(i, j) + 1)) for j in range(n)]
        for i in range(n)
    ]


def inverse(n, r):
    g = kernel(n, r)
    for i, j in product(range(n), repeat=2):
        x = g[i][j]
        if i:
            x -= r * g[i - 1][j]
        if i + 1 < n:
            x += r * r * g[i][j] - r * g[i + 1][j]
        assert x == int(i == j)
    return n * n


def path(n):
    w = [(n - i // 2 if i % 2 == 0 else (i + 1) // 2) for i in range(n)]
    assert sorted(w) == list(range(1, n + 1))
    costs = [a + b for a, b in zip([0] + w, w + [0])]
    assert max(costs) == (n + 1 if n >= 2 else 1)
    assert sum(costs) == n * (n + 1)
    for lost in range(n + 1):
        rows = [
            {w[j] for j in (i - 1, i) if 0 <= j < n} for i in range(n + 1) if i != lost
        ]
        for _ in range(n):
            col = next(next(iter(s)) for s in rows if len(s) == 1)
            for s in rows:
                s.discard(col)
        assert not any(rows)
    return n + 1


def lattice(d, b):
    # Clear by b^(m+d) on row m. Difference rows, then difference columns.
    a = [
        [int(b ** (m + d) * x) for x in row]
        for m, row in enumerate(kernel(d + 1, Q(1, b)))
    ]
    for i in range(d, 0, -1):
        a[i] = [x - y for x, y in zip(a[i], a[i - 1])]
    for row in a:
        for i in range(d):
            row[i] -= b * row[i + 1]
    assert a[0] == [0] * d + [1]
    for i in range(1, d + 1):
        assert a[i][:-1] == [-(b ** (d + i + 1)) if i == k + 1 else 0 for k in range(d)]
    return [1] + [b ** (d + i + 1) for i in range(1, d + 1)]


def walk(h, j, twist, r):
    # First edge squared 1+r^2 (tree) or 1 with a signed loop at the root.
    a = [Q(1)] + [Q(0)] * h
    for _ in range(j):
        v = [Q(0)] * (h + 1)
        for k, x in enumerate(a):
            if k < h:
                v[k + 1] += x
            if k:
                v[k - 1] += x * (1 + r * r if k == 1 and not twist else 1)
            if k == 0:
                v[0] += twist * r * x
        a = v
    return a[0]


def tree(h, r):
    n = 2 * h + 2
    for j in range(n + 1):
        avg = sum(walk(h, j, s, r) for s in [-1, 1]) / 2
        k = walk(h, j, 0, r)
        bulk = walk(h + 1, j, 0, r)
        assert bulk - k == ((1 + r * r) if j == n else 0)
        assert avg - k == (r * r if j == n else 0)
        # Expand x^j in SU(2) characters independently by ballot counts.
        for s in (-1, 1):
            t = sum(
                (comb(j, i) - (comb(j, i - 1) if i else 0)) * (s * r) ** (j - 2 * i)
                for i in range(1 + j // 2)
            )
            assert t == walk(h + 1, j, s, r)
    return list(map(str, [bulk, k, avg]))


def delays():
    # Dimension three. The two conjugate unit roots have sum 3/2.
    a, b = Q(2), Q(3, 2)
    small = []
    big = []
    for j in [1, 2, 3]:
        r = Q(1, 2**j)
        x = (-1) ** j + b
        y = 1 + (-1) ** j * r
        small.append(list(map(str, [x, y, r * x, r * y + (-1) ** j])))
        x = 4 + (2 * (-1) ** (j // 2) if j % 2 == 0 else 0) + 10 * int(j % 5 == 0)
        big.append(list(map(str, [x, 8 * r, r * x, 8 * (1 + r * r)])))
        a, b = b, Q(3, 2) * b - a
    for table in (small, big):
        assert all(x == y and u != v for x, y, u, v in table[:2])
        assert table[-1][0] != table[-1][1]
    return {"three": small, "sixteen": big}


def run():
    return {
        "inverse_entries": sum(
            inverse(n, r)
            for n in range(1, 14)
            for r in [Q(1, 2), Q(1, 3), Q(3, 5), Q(9, 10)]
        ),
        "deleted_vertices": sum(map(path, range(1, 21))),
        "cleared_by_row": [lattice(d, b) for b in [2, 3] for d in range(9)],
        "moments": [tree(h, Q(1, 2)) for h in range(7)],
        "returns": delays(),
    }


if __name__ == "__main__":
    emit(run)

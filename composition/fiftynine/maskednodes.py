"""Two Bolza twists, one node sensor and a directly checked Frobenius address."""

from collections import Counter
from itertools import combinations, product
from math import isqrt


# Coordinates of M^j H^d tau^c. H^2=M^4, tau acts by conjugation by H.
def mul(x, y):
    j, d, c = x
    k, f, b = y
    return (j + (3 if c ^ d else 1) * k + 4 * d * f) % 8, d ^ f, c ^ b


def word(j, c, e, a, sign=0):
    return mul((j + a * c + 4 * sign, 0, c), (e, e, 0))


def rad(x, y):
    j, c, e = x
    k, b, d = y
    return (j + (3 if c ^ e else 1) * k) % 8, c ^ b, e ^ d


def rotation(x):
    j, d, c = x
    return j % 4, d ^ c


def axis(x, v):
    j, d = rotation(x)
    a, b, t = v
    if d:
        a, t = -a, -t
    for _ in range(j):
        a, b = -b, a
    return a, b, t


UNITS = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]


def negative(v):
    return tuple(-a for a in v)


def read(x):
    tr = sum(axis(x, v)[i] for i, v in enumerate(UNITS))
    vertices = [*UNITS, *map(negative, UNITS)]
    perm = [vertices.index(axis(x, negative(v) if x[2] else v)) for v in vertices]
    fixed = sum({perm[i], perm[j]} == {i, j} for i, j in combinations(range(6), 2))
    return tr, 1 + fixed


def group():
    radicals = list(product(range(8), range(2), range(2)))
    for x, y in product(radicals, repeat=2):
        for a in (1, 3):
            defect = (x[1] ^ (x[2] if a == 3 else 0)) * y[1]
            assert mul(word(*x, a), word(*y, a)) == word(*rad(x, y), a, defect)
    gens = [(word(*x, 1), word(*x, 3)) for x in [(1, 0, 0), (0, 1, 0), (0, 0, 1)]]
    start = ((0, 0, 0), (0, 0, 0))
    reached = {start}
    todo = [start]
    while todo:
        g, h = todo.pop()
        for u, v in gens:
            pair = mul(g, u), mul(h, v)
            if pair not in reached:
                todo.append(pair)
                reached.add(pair)
    expected = {
        (word(*x, 1, b), word(*x, 3, d))
        for x in radicals
        for b, d in product((0, 1), repeat=2)
    }
    assert len(reached) == 64 and reached == expected
    # A quarter-turn destroys commutation in the rotation group.
    s, bad = word(0, 0, 1, 1), word(0, 1, 0, 2)
    assert rotation(mul(s, bad)) != rotation(mul(bad, s))
    table = Counter()
    for g, h in reached:
        assert g[2] == h[2] and (g[0] - h[0]) % 2 == 0
        left, right = read(g), read(h)
        assert sum(left) == sum(right)
        table[(*left, *right)] += 1
    assert sum(n for (_, f, _, t), n in table.items() if f != t) == 8
    for x in radicals:
        mismatch = read(word(*x, 1))[1] != read(word(*x, 3))[1]
        assert mismatch == (x[1] == x[2] == 1 and x[0] % 2 == 0)
    return [[*row, count] for row, count in sorted(table.items())]


def lifts(p):
    """Solve the p-th power equation for u over both degree-one places."""
    c = int(p % 8 == 3)
    e = int(pow(5, (p - 1) // 2, p) != 1)
    nonresidue = next(n for n in range(2, p) if pow(n, (p - 1) // 2, p) != 1)
    roots = {i * i % p: i for i in range(1, (p + 1) // 2)}

    def sqrt(v):
        if v % p in roots:
            return roots[v % p], 0
        return 0, roots[v * pow(nonresidue, -1, p) % p]

    def times(v, w):
        a, b = v
        x, y = w
        return (a * x + nonresidue * b * y) % p, (a * y + b * x) % p

    def power(v, n):
        out = (1, 0)
        while n:
            if n & 1:
                out = times(out, v)
            n //= 2
            v = times(v, v)
        return out

    def divide(v, w):
        return times(v, power(w, p * p - 2))

    # zeta - zeta^(-1) = sqrt(-2), zeta^2 = i.
    for sign in (-1, 1):
        line = set()
        for s, t in product((-1, 1), repeat=2):
            zeta = divide(
                (sign * roots[p - 2] + s * sqrt(2)[0], s * sqrt(2)[1]), (2, 0)
            )
            assert power(zeta, 4) == (p - 1, 0)
            a, b = sqrt(5)
            A, B = (4 + t * a, t * b), (4 - t * a, -t * b)
            alpha = times(A, power(B, 3))
            factor = times(power(alpha, p // 8), power(B, e))
            diff = (p % 8) - 3**e
            choices = set()
            for j in range(8):
                value = divide(power(zeta, j * 3**e), factor)
                if diff == 0:
                    ok = value == (1, 0)
                else:
                    assert abs(diff) == 2
                    ok = power(value, 4) == (
                        alpha if diff == 2 else divide((1, 0), alpha)
                    )
                if ok:
                    choices.add((j, c, e))
            assert len(choices) == (1 if diff == 0 else 4)
            line.update(choices)
        yield sorted(line)


def primes():
    cells = Counter()
    active = []
    sizes = Counter()
    for p in range(7, 5001):
        if (
            p % 8 not in (1, 3)
            or p == 11
            or any(p % i == 0 for i in range(2, isqrt(p) + 1))
        ):
            continue
        key = tuple(int(pow(d, (p - 1) // 2, p) != 1) for d in (-1, 5, 11))
        for choices in lifts(p):
            cells[key] += 1
            sizes[len(choices)] += 1
            if key == (1, 1, 0) and p not in active:
                active.append(p)
            for x in choices:
                assert (x[1], x[2], x[0] % 2) == key
                y = (0, 0, 0)
                for k in range(1, 5):
                    y = rad(y, x)
                    left, right = (read(word(*y, a)) for a in (1, 3))
                    assert sum(left) == sum(right)
                    assert (left[1] != right[1]) == (key == (1, 1, 0) and k % 2 == 1)
    return {
        "places": sum(cells.values()),
        "cells": [[*r, n] for r, n in sorted(cells.items())],
        "possible_indices": sorted(sizes.items()),
        "active_primes": active,
    }


def run(times, inputs):
    return {"trace_and_nodes": group(), "prime_check": primes()}

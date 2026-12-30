"""Integral recovery and direct Smith checks on finite split fibres."""

import random
from collections import Counter
from itertools import product
from math import gcd, prod

from sympy import ZZ, Matrix, factorint
from sympy.matrices.normalforms import smith_normal_form

from .siblings import add, diagonal, readings, scale, shift, unit


def phase_rows(d, k):
    assert 1 <= k <= d
    out = []
    if k == 1 or k < d or d == 2:
        out.append((0,) * d)
    if d == 1:
        return out
    for i in range(1 if d == 2 else k):
        a = unit(d, i)
        out.extend([a, scale(a, -1)])
    return out


def packets(rows, array):
    """The input is a general d×d array. Each cell has q multiplicities."""
    d = len(array)
    return [
        add(*(shift(array[i][j], r[i] + r[j]) for i, j in product(range(d), repeat=2)))
        for r in rows
    ]


def difference(x, a):
    return add(x, scale(shift(x, a), -1))


def integrate(y, a, zero_sum):
    """Solve (1-T^a)x=y on one orbit, fixing sum zero or minimum zero."""
    n = len(y)
    if sum(y) or gcd(a, n) != 1:
        raise ValueError("need a zero sum and a cyclic traversal")
    x = [0] * n
    for i in range(1, n):
        j = i * a % n
        x[j] = x[(j - a) % n] + y[j]
    if zero_sum:
        m, r = divmod(sum(x), n)
        if r:
            raise ValueError("nonintegral primitive of sum zero")
    else:
        m = min(x)
    w = tuple(z - m for z in x)
    assert difference(w, a) == y
    return w


def invert(lst):
    x = integrate(shift(lst, 2), 2, True)
    y = integrate(x, 1, True)
    return integrate(y, 1, False)


def decode(d, k, p):
    """Use only the packets. Requires one gap on each requested orbit."""
    assert len(p) == len(phase_rows(d, k))
    if d == 1:
        return p
    if len(p) % 2:
        total = add(shift(p[0], 1), scale(shift(p[0], -1), -1))
        p = p[1:]
    else:
        total = None
    a, c = [], []
    for left, right in zip(p[::2], p[1::2], strict=True):
        a.append(add(shift(right, 1), scale(shift(left, -1), -1)))
        c.append(add(left, scale(right, -1)))
    if total is None:
        sums = add(*a)
        if any(z % (d - 2) for z in sums):
            raise ValueError("inconsistent incidence total")
        total = tuple(z // (d - 2) for z in sums)
    keys = [add(total, scale(add(x, y), -1)) for x, y in zip(a, c, strict=True)]
    if d == k == 2:
        keys.append(add(keys[0], difference(difference(a[0], 1), -1)))
    return [invert(v) for v in keys]


def trial(d, k, q, gen):
    rows = phase_rows(d, k)

    def cell(i, j):
        # Even the off-diagonal cells here can be much larger than q.
        x = [gen.randrange(9) for _ in range(q)]
        if i == j:
            x[gen.randrange(q)] = 0
        return tuple(x)

    arr = [[cell(i, j) for j in range(d)] for i in range(d)]
    outputs = packets(rows, arr)
    assert decode(d, k, outputs) == [arr[i][i] for i in range(k)]
    return sum(outputs[0])


def expected(d, k, q):
    """Nontrivial cyclic summands of the cokernel, plus its free rank."""
    if d == 1:
        return [], 0
    if k < d or d == 2:
        m = 1 if d == 2 else k
        return [q] * m, 2 * m
    return [q] * (d - 1) + [d - 2] * (q - 3) + [q * (d - 2)] * 2, 2 * d - 1


def direct(d, k, q):
    rows = phase_rows(d, k)
    # Complete matrix on all d^2 ordered labels and all q powers.
    m = Matrix.zeros(q * len(rows), d * d * q)
    for ell, u in enumerate(rows):
        for i, j, h in product(range(d), range(d), range(q)):
            m[q * ell + (u[i] + u[j] + h) % q, q * (d * i + j) + h] = 1
    diag = [abs(int(x)) for x in smith_normal_form(m, domain=ZZ).diagonal() if x]
    summands, free = expected(d, k, q)

    def elementary(xs):
        return Counter((p, c) for x in xs for p, c in factorint(x).items())

    assert m.rows - len(diag) == free and elementary(diag) == elementary(summands)
    assert prod(diag) == prod(summands)
    return {
        "d": d,
        "k": k,
        "q": q,
        "shape": m.shape,
        "smith": sorted(Counter(diag).items()),
        "free": free,
        "torsion": prod(diag),
    }


def boundary(q):
    """A full orbit may be moved between two cells, even with tensor inputs."""
    rows = phase_rows(3, 3)
    # Trade complete orbits on the left while the right entries remain singletons.
    n = 2 * q
    r = tuple(int(i % 2 == 0) for i in range(n))
    s = shift(r, 1)
    X, Y = ((r, s, r), (unit(n),) * 3), ((s, r, r), (unit(n),) * 3)
    probes = [(scale(u, 2), scale(u, 2)) for u in rows]
    assert readings(probes, X) == readings(probes, Y)
    assert diagonal(X, 3) != diagonal(Y, 3)
    return {
        "phase_order": q,
        "ranks": [q, 1],
        "observed_mass": sum(readings(probes, X)[0]),
    }


def run():
    seed = random.Random(5718)
    tests = []
    for q in (3, 5, 7, 9, 15, 21):
        counts = [
            trial(d, k, q, seed)
            for d in range(1, 9)
            for k in range(1, d + 1)
            for _ in range(3)
        ]
        tests.append({"period": q, "trials": len(counts), "largest_total": max(counts)})
    return {
        "integral": tests,
        "gaps_needed": [boundary(q) for q in (3, 5, 9)],
        "smith": [
            direct(*case)
            for case in [
                (1, 1, 3),
                (2, 1, 5),
                (2, 2, 7),
                (3, 2, 9),
                (3, 3, 3),
                (3, 3, 7),
                (4, 4, 5),
                (5, 5, 3),
                (5, 5, 5),
                (6, 6, 3),
                (6, 6, 5),
                (5, 5, 9),
            ]
        ],
    }

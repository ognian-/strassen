"""Exact list collisions for the finite split-fibre problem.

Entries are signed multiplicities on a cyclic group, with primitive evaluation
tested by integer polynomial division. All final checks compare full arrays
of multiplicities. Input slots in the two products can have different ranks.
"""

import json
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, permutations
from math import factorial

from sympy import cyclotomic_poly, factorint


def unit(n, i=0):
    return tuple(int(k == i % n) for k in range(n))


def shift(x, k):
    k %= len(x)
    return x[-k:] + x[:-k]


def add(*args):
    return tuple(sum(t) for t in zip(*args, strict=True))


def scale(x, a):
    return tuple(a * j for j in x)


def nz(x):
    return [(i, u) for i, u in enumerate(x) if u]


def mul(x, y):
    assert len(x) == len(y)
    z = [0] * len(x)
    right = nz(y)
    for i, a in nz(x):
        for j, b in right:
            z[(i + j) % len(x)] += a * b
    return tuple(z)


@lru_cache(None)
def modulus(n):
    return tuple(
        reversed([int(a) for a in cyclotomic_poly(n, polys=True).all_coeffs()])
    )


def primitive(x):
    """Whether evaluation at a primitive root is nonzero."""
    poly = modulus(len(x))
    c = list(x)
    while len(c) >= len(poly):
        if c[-1]:
            k = len(c) - len(poly)
            a = c[-1]
            for i, b in enumerate(poly):
                c[k + i] -= a * b
        assert c.pop() == 0
    return any(c)


def det(n, square):
    c = [0] * n
    for p in permutations(range(len(square))):
        inv = sum(a > b for a, b in combinations(p, 2))
        c[sum(row[j] for row, j in zip(square, p, strict=True)) % n] += (-1) ** inv
    return tuple(c)


def cofactor(n, rows):
    d = len(rows) + 1
    return tuple(
        scale(det(n, [x[:j] + x[j + 1 :] for x in rows]), (-1) ** j) for j in range(d)
    )


def dot(v, x):
    return add(*(shift(z, a) for z, a in zip(x, v, strict=True)))


def diagonal(pair, k):
    x, y = pair
    return [mul(a, b) for a, b in zip(x[:k], y[:k], strict=True)]


def readings(rows, pair):
    x, y = pair
    return [mul(dot(u, x), dot(v, y)) for u, v in rows]


def active(n, rows):
    """Cofactor inputs and supports for a single factor."""
    seq = {}
    d = len(rows[0])
    for subset in combinations(rows, d - 1):
        x = cofactor(n, subset)
        if any(map(primitive, x)):
            support = frozenset(
                i for i, row in enumerate(rows) if primitive(dot(row, x))
            )
            seq[x] = support
    return list(seq.items())


def nonzero_difference(a, b):
    return primitive(add(a, scale(b, -1)))


def witness(n, rows, k):
    """Find a scalar failure using only the cofactor pairs from the proof."""
    U, V = zip(*rows, strict=True)
    table = {}
    pairs = []
    left, right = active(n, U), active(n, V)
    d = len(U[0])
    for x, s in left:
        for y, t in right:
            if len(s & t) > 1:
                continue
            if not s & t:
                z = ((0,) * n,) * d
                if any(map(primitive, diagonal((x, y), k))):
                    pairs.append(((x, y), (z, z), None))
                continue
            (i,) = s & t
            c = mul(dot(U[i], x), dot(V[i], y))
            assert primitive(c)
            if i in table:
                u, v, h = table[i]
                a = (tuple(mul(z, h) for z in x), y)
                b = (tuple(mul(z, c) for z in u), v)
                if any(
                    nonzero_difference(r, l)
                    for r, l in zip(diagonal(a, k), diagonal(b, k), strict=True)
                ):
                    pairs.append((a, b, i))
            else:
                table[i] = (x, y, c)
    assert pairs
    return pairs


def short_mask(n, d):
    assert n % 6 == 0
    q = unit(n)
    for p in sorted(factorint(n)):
        if p <= max(3, factorial(d)):
            q = add(q, scale(shift(q, n // p), -1))
    return q


def positive_slot(n, x, y, q):
    """Give two lists identical corrections. Preserve all surviving frequencies."""
    x, y = mul(x, q), mul(y, q)
    assert sum(x) == sum(y) == 0
    neg = tuple(max(0, -a, -b) for a, b in zip(x, y, strict=True))
    pad = add(neg, shift(neg, n // 2))
    return add(x, pad), add(y, pad)


def pad_to(n, x, size):
    coins = size - sum(x)
    assert coins >= 0 and coins != 1
    p = list(x)
    if coins % 2:
        for j in (0, n // 3, 2 * n // 3):
            p[j] += 1
        coins -= 3
    for j in (0, n // 2):
        p[j] += coins // 2
    assert min(p) >= 0 and sum(p) == size
    return tuple(p)


def side(n, a, b, q, minimum=1):
    slots = [positive_slot(n, x, y, q) for x, y in zip(a, b, strict=True)]
    m = max(minimum, max(sum(x) for x, _ in slots))
    while any(m - sum(x) == 1 for x, _ in slots):
        m += 1
    return tuple(tuple(pad_to(n, r[j], m) for r in slots) for j in range(2))


def lift(n, a, b, q):
    left = side(n, a[0], b[0], q)
    right = side(n, a[1], b[1], q)
    return (left[0], right[0]), (left[1], right[1])


def cost(pair):
    return [sum(x[0]) for x in pair]


def description(n, rows, k):
    d = len(rows[0][0])
    q = short_mask(n, d)
    assert primitive(q)
    failures = witness(n, rows, k)

    def score(data):
        a, b, _ = data
        xy = cost(lift(n, a, b, q)[0])
        return sum(xy), max(xy)

    a, b, index = min(failures, key=score)
    X, Y = lift(n, a, b, q)
    assert all(min(x) >= 0 for p in (X, Y) for side_ in p for x in side_)
    assert cost(X) == cost(Y)
    assert all(
        not nonzero_difference(x, y)
        for x, y in zip(readings(rows, a), readings(rows, b), strict=True)
    )
    obs = readings(rows, X)
    assert obs == readings(rows, Y)
    diff = [
        i
        for i, (r, l) in enumerate(zip(diagonal(X, k), diagonal(Y, k), strict=True))
        if nonzero_difference(r, l)
    ]
    assert diff

    def compact(lists):
        return [[nz(z) for z in v] for v in lists]

    return {
        "period": n,
        "d": d,
        "targets": k,
        "rows": rows,
        "singleton_row": index,
        "ranks": cost(X),
        "different_targets": diff,
        "inputs": [compact(X), compact(Y)],
        "common_observation_sha256": sha256(json.dumps(obs).encode()).hexdigest(),
        "observed_mass_per_row": sum(obs[0]),
        "witnesses": len(failures),
        "multiplier": nz(q),
    }


def panel(powers, first, second, unit_step=1):
    return [[[(unit_step * r * j) for j in a] for a in (first, second)] for r in powers]


def extra_frequency():
    # A true dependence at a primitive sixth root fails after squaring.
    rows = [[0, 3, 1, 4], [0, 3, 2, 5], [0, 1, 3, 4], [0, 1, 4, 3]]
    f = det(6, rows)
    assert not primitive(f) and primitive(
        det(6, [[2 * x for x in row] for row in rows])
    )
    assert any(f) and not any(mul(f, short_mask(6, 4)))
    return {
        "rows": rows,
        "determinant": f,
        "squared": det(6, [[2 * x for x in row] for row in rows]),
    }


def run():
    # Rows 0..3 have ranks two and one. The complements are independent.
    dense = [[(0, 0, i % 2, i % 2), (0, 0, 0, 0)] for i in range(4)]
    dense.extend(
        [
            [(0, 1, 0, 0), (0, 1, 0, 0)],
            [(0, 0, 0, 1), (0, 0, 1, 0)],
            [(0, 1, 1, 0), (0, 0, 0, 1)],
        ]
    )
    return {
        "collapsed_frequency": extra_frequency(),
        "mixed_full_spark": description(
            42, panel(range(5), (0, 1, 3), (0, 2, 6), 6), 3
        ),
        "mixed_partial": description(42, panel(range(4), (0, 1, 3), (0, 2, 6), 6), 2),
        "equal_slots": description(6, panel(range(5), (0, 1, 3), (0, 1, 3)), 3),
        "dense_rows": description(6, dense, 4),
    }

"""Positive lifts of small integral profiles on finite prime vector spaces."""

from collections import Counter
from itertools import product
from math import gcd

from .affine import frames, grids


def coordinates(p, r):
    return tuple(f for (f,) in frames(p, r, 1))


def dot(p, f, x):
    return sum(a * b for a, b in zip(f, x, strict=True)) % p


def read(p, r, counts):
    return tuple(
        tuple(
            sum(n for n, v in zip(counts, pts, strict=True) if v == b) for b in range(p)
        )
        for pts in evaluation(p, r)
    )


def evaluation(p, r):
    return tuple(tuple(dot(p, f, x) for x in grids(p, r)) for f in coordinates(p, r))


def inverse(p, r, profiles, ev=None):
    """Return p^(r-1) times the unique signed table."""
    M = sum(profiles[0])
    if not all(len(m) == p and sum(m) == M for m in profiles):
        raise ValueError("the totals must agree")
    if ev is None:
        ev = evaluation(p, r)
    base = M * ((p ** (r - 1) - 1) // (p - 1))
    return tuple(
        sum(m[b] for m, b in zip(profiles, values, strict=True)) - base
        for values in zip(*ev, strict=True)
    )


def plane_maps(p, r):
    """For each canonical dual plane, identify its indexed and rescaled profiles."""
    cols = coordinates(p, r)
    for f, g in frames(p, r, 2):
        take = []
        for a, b in coordinates(p, 2):
            h = tuple((a * x + b * y) % p for x, y in zip(f, g, strict=True))
            c = next(x for x in h if x)
            k = pow(c, -1, p)
            j = cols.index(tuple(x * k % p for x in h))
            take.append((j, tuple(z * k % p for z in range(p))))
        yield tuple(take)


def planes(p, r, profiles, maps=None):
    if maps is None:
        maps = plane_maps(p, r)
    for take in maps:
        yield tuple(tuple(profiles[j][b] for b in slots) for j, slots in take)


def lists(p, M):
    if p == 1:
        yield (M,)
    else:
        for i in range(M + 1):
            for tail in lists(p - 1, M - i):
                yield (i, *tail)


def classify(p, r, M):
    """Exhaust full directional arrays. Do not start with a global object."""
    total = Counter()
    ev = evaluation(p, r)
    pl = evaluation(p, 2)
    maps = tuple(plane_maps(p, r))
    denom = p ** (r - 1)
    for rows in product(lists(p, M), repeat=len(ev)):
        total["arrays"] += 1
        v = inverse(p, r, rows, ev)
        positive = min(v) >= 0
        if r == 2:
            local = positive
            D = min_zero = sum(m.count(0) for m in rows)
            # At the boundary, test the incidence criterion independently.
            if M == p:
                works = all(
                    z == 0
                    for z, x in zip(v, zip(*ev, strict=True), strict=True)
                    if any(m[b] == 0 for m, b in zip(rows, x, strict=True))
                )
                assert positive == works
        else:
            local = True
            min_zero = p * (p + 1)
            for pair in planes(p, r, rows, maps):
                W = inverse(p, 2, pair, pl)
                local &= min(W) >= 0
                D = sum(m.count(0) for m in pair)
                min_zero = min(D, min_zero)
        assert positive == local
        if not positive:
            continue
        total["positive"] += 1
        d = denom // gcd(denom, *v)
        total[f"denom_{d}"] += 1
        assert M == p or d == 1
        if M == p:
            assert (min_zero <= p - 2) == (d > 1)
            assert (sum(m.count(0) for m in rows) <= p - 2) == (d == denom)
        assert read(p, r, v) == tuple(tuple(denom * n for n in m) for m in rows)
    return dict(p=p, r=r, mass=M, **total)


def boundary(p, r):
    """All plane quotients positive is too weak at p+1."""
    rows = ((1, 2) + (1,) * (p - 2),) * len(coordinates(p, r))
    v = inverse(p, r, rows)
    assert v[0] == min(v) == 1 - (p ** (r - 1) - 1) // (p - 1) < 0
    count = 0
    for m in planes(p, r, rows):
        count += 1
        assert min(inverse(p, 2, m)) >= 0
    # Delete the two coordinates. Coefficients below are in half units.
    axis = tuple(int((x == 0) != (y == 0)) for x, y in grids(p, 2))
    inc = read(p, 2, axis)
    unknown = [
        f for f, m in zip(coordinates(p, 2), inc, strict=True) if any(x % 2 for x in m)
    ]
    assert sum(axis) == 2 * (p - 1) and set(unknown) == {(1, 0), (0, 1)}
    return {
        "p": p,
        "r": r,
        "planes": count,
        "negative_numerator": v[0],
        "denominator": p ** (r - 1),
        "omission_mass": p - 1,
    }


def unusual(p):
    rows = []
    for f in coordinates(p, 2):
        m = [1] * p
        if 0 in f:
            m[0] = 0
            m[1] = 2
        if f == (1, 1):
            m[0] = 2
            m[1] = 0
        rows.append(tuple(m))
    v = inverse(p, 2, rows)
    assert min(v) == 0 and sum(v) == p * p and max(v) < p
    assert read(p, 2, v) == tuple(tuple(p * x for x in m) for m in rows)
    return {"p": p, "numerator_histogram": dict(Counter(v))}


def run():
    return {
        "exhaustive": [
            classify(p, r, M)
            for p, r in [(2, 2), (2, 3), (3, 2)]
            for M in range(1, p + 1)
        ],
        "plane_obstructions": [boundary(p, 3) for p in (2, 3, 5, 7)],
        "three_zero_lines": [unusual(p) for p in (5, 7, 11, 13)],
    }

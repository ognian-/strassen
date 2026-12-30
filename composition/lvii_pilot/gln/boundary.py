"""Minimal incompatible families in the split-place twist experiment.

Indices are vectors over a prime field. A group element acts by translating
the list of exponents of p-th roots. The controls compare complete histograms.
"""

from collections import Counter
from itertools import product
from math import comb, isqrt


def table(p, r):
    v = list(product(range(p), repeat=r))
    return [[sum(i * j for i, j in zip(x, y, strict=True)) % p for x in v] for y in v]


def hist(p, exps):
    c = Counter(x % p for x in exps)
    return tuple(c[i] for i in range(p))


def tensor(a, b):
    p = len(a)
    return tuple(sum(u * b[(i - j) % p] for j, u in enumerate(a)) for i in range(p))


def target(q, p, s=1, t=1):
    return tuple(s * t * (q * (q - 2) // p + int(i == 0)) for i in range(p))


def singleton(x, p):
    return tuple(int(i == x % p) for i in range(p))


def scaled_read(twists, lists):
    p = len(lists[0])
    rows = list(zip(twists, lists, strict=True))
    return tuple(sum(v[(i - e) % p] for e, v in rows) for i in range(p))


def grouped(p, q, s, t):
    ranks = [(q - 1) * s * t] + [(q - 2) * s * t] * (q - 1)
    if ranks[1] % p:
        return None
    h = ranks[1] // p
    return [tuple(h + int(a == 0) * s * t for a in range(p))] + [(h,) * p] * (q - 1)


def paired(p, actions, s, t):
    """The common positive product after lifting both slot ranks."""
    assert s % p == t % p == 0
    q = len(actions)
    a = [(s // p,) * p] * (q - 1)
    b = [(t // p,) * p] * (q - 1)
    j = next(j for j in range(1, q) if all((e[j] + e[1]) % p == 0 for e in actions))
    a[0] = (s,) + (0,) * (p - 1)
    b[j - 1] = (t,) + (0,) * (p - 1)
    return a, b


def family(p, r):
    a = table(p, r)
    q = len(a)
    assert q > 2
    same = 0
    for omit, base in enumerate(a):
        for i, k in enumerate(a):
            h = hist(p, (u - v for u, v in zip(k, base, strict=True)))
            assert (h == (q // p,) * p) == (i != omit)
            x = hist(p, (k[j] - base[j] for j in range(1, q)))
            assert (tensor(x, x) == target(q, p)) == (i != omit)
            same += i != omit
    cases = []
    for s, t in [(1, 1), (p, 1), (p, p), (p, 2 * p)]:
        z = grouped(p, q, s, t)
        if z:
            assert list(map(sum, z)) == [(q - 1) * s * t] + [(q - 2) * s * t] * (q - 1)
            assert all(scaled_read(k, z) == target(q, p, s, t) for k in a)
        if s % p == t % p == 0:
            b, c = paired(p, a, s, t)
            assert all(
                tensor(scaled_read(k[1:], b), scaled_read(k[1:], c))
                == target(q, p, s, t)
                for k in a
            )
        cases.append(bool(z))
    assert cases == [p == 2, True, True, True]
    assert sum((-1) ** (i - 1) * comb(q, i) for i in range(1, q)) == 1 + (-1) ** (q - 2)
    return {
        "prime": p,
        "dimension": r,
        "tests": q,
        "proper_checks": same,
        "histogram": target(q, p),
        "grouped_ranks_1_1": cases[0],
    }


def brute(p, r):
    """All pairs of single-root assignments, after dividing out one scalar."""
    a = table(p, r)
    q = len(a)

    def slot(xs):
        return [hist(p, (i + j for i, j in zip(k[1:], xs, strict=True))) for k in a]

    left = [slot((0, *x)) for x in product(range(p), repeat=q - 2)]
    right = [slot(x) for x in product(range(p), repeat=q - 1)]
    wanted = target(q, p)
    cover = Counter()
    for x in left:
        for y in right:
            bad = tuple(
                i
                for i, (l, r) in enumerate(zip(x, y, strict=True))
                if tensor(l, r) != wanted
            )
            cover[bad] += 1
    assert not cover[()] and all(cover[i,] == 1 for i in range(q))
    assert sum(cover.values()) == p ** (2 * q - 3)
    return {
        "prime": p,
        "tests": q,
        "assignments": sum(cover.values()),
        "miss_one": [cover[i,] for i in range(q)],
        "miss_counts": [
            sum(k for b, k in cover.items() if len(b) == j) for j in range(q + 1)
        ],
    }


def modfour(r):
    """All odd coefficient patterns modulo four, with the origin vacant."""
    n = 2**r
    checks = 0
    for tail in product((1, 3), repeat=n - 1):
        a = (0, *tail)
        for k in range(1, n):
            assert sum(a[j] * a[j ^ k] for j in range(n)) % 4 == 2
        checks += 1
    return checks


def prime_case(p, r, n):
    """Repeat each address n times and remove just the first zero."""
    a = table(p, r)
    q = len(a)
    d = q * n - 1
    assert p > 2 and n % p == 1 and d > 1 and all(d % i for i in range(2, 1 + isqrt(d)))
    assert n * (q * n - 2) % p != 0
    assert d * d == n * (q * n - 2) * q + 1
    desired = tuple(n * q * (n * q - 2) // p + int(i == 0) for i in range(p))
    for k in a[1:]:
        h = hist(p, (z for i, z in enumerate(k) for _ in range(n - int(i == 0))))
        assert tensor(h, h) == desired
    return {
        "prime": p,
        "dimension": r,
        "tests": q,
        "multiplicity": n,
        "degree": d,
        "common": desired,
    }


def run():
    return {
        "prime_degree": [
            prime_case(p, r, n)
            for p, r, n in [(3, 1, 1), (3, 1, 4), (3, 2, 10), (3, 3, 4), (5, 1, 6)]
        ],
        "families": [
            family(p, r)
            for p, r in (
                (3, 1),
                (2, 2),
                (5, 1),
                (7, 1),
                (2, 3),
                (3, 2),
                (11, 1),
                (2, 4),
                (5, 2),
                (3, 3),
                (2, 5),
                (7, 2),
                (2, 6),
                (3, 4),
                (11, 2),
            )
        ],
        "independent": [brute(p, r) for p, r in ((3, 1), (2, 2), (5, 1), (2, 3))],
        "binary_mod_four": [[2**r, modfour(r)] for r in (2, 3, 4)],
    }

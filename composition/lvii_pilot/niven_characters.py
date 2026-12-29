"""Multiplicative characters of address changes, compared to direct additive readings."""

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations
from math import comb, gcd

from .niven import (
    LABELS,
    LIMIT,
    cyclo,
    divisors,
    divmod_monic,
    mirror,
    mu,
    primitive,
    replay,
    square,
    stab,
    units,
)


def characters(m):
    # Exponents are in Z/h. Extend over one cyclic quotient at a time.
    G = sorted({mirror(m, j) for j in units(m)})
    h = len(G)
    chars = [{1: 0}]
    while len(chars[0]) != h:
        H = sorted(chars[0])
        b = next(j for j in G if j not in H)
        cosets = [1]
        g = b
        while g not in H:
            cosets.append(g)
            g = mirror(m, g * b)
        d = len(cosets)
        chars = [
            {
                mirror(m, j * r): (chi[j] + i * k) % h
                for i, r in enumerate(cosets)
                for j in H
            }
            for chi in chars
            for k in range(h)
            if (k * d - chi[g]) % h == 0
        ]
        assert len(chars) == len(chars[0])
    assert len({tuple(c[j] for j in G) for c in chars}) == h
    return [{j: chi[mirror(m, j)] for j in units(m)} for chi in chars]


def layer(m):
    if m == 1:
        return {}
    # Same kernel means the characters are Galois conjugate.
    by_kernel = {}
    for char in characters(m):
        kernel = tuple(j for j in char if not char[j])
        if len(kernel) == len(char) or kernel in by_kernel:
            continue
        f = next(
            d for d in divisors(m) if all((j - 1) % d or not u for j, u in char.items())
        )
        k = len(char) // len(kernel)
        c = {j % f: (2 * k * u) // len(char) for j, u in char.items()}
        assert len(c) == len(units(f))
        assert all(c[j % f] * len(char) == 2 * k * u for j, u in char.items())
        by_kernel[kernel] = (f, k, c)
    return by_kernel


@cache
def degree(m):
    return len(units(m))


def ratio(m, r):
    assert degree(m) % degree(r) == 0
    return degree(m) // degree(r)


def weights(m, j):
    g = gcd(m, j)
    r = m // g
    assert r > 1
    return (r, j // g)


def compare(m, labels, general=False):
    modes = layer(m)
    W = {}
    for key, (f, k, log) in modes.items():
        W[key] = {}
        for r in divisors(m):
            if r % f:
                continue
            row = [ratio(m, r)] + [0] * (k - 1)
            for p in divisors(r):
                if len(divisors(p)) == 2 and f % p:
                    u = log[p % f]
                    row = [a - row[(i + u) % k] for i, a in enumerate(row)]
            W[key][r] = row

    @cache
    def coeff(j):
        r, w = weights(m, j)
        out = []
        for key, (f, k, log) in modes.items():
            val = W[key].get(r)
            if val is None:
                out.append((0,) * (degree(k)))
                continue
            u = log[w % f]
            out.append(divmod_monic(val[-u:] + val[:-u], cyclo(k))[1])
        return sum(cyclo(r)) ** ratio(m, r), out

    left, right = {}, {}
    histogram = Counter()
    if general:
        targets = [
            (n, [(d, mu(n // d)) for d in divisors(n) if mu(n // d)])
            for n in labels
            if m != n
        ]
    else:
        targets = [
            (p * q, [(1, 1), (p * q, 1), (p, -1), (q, -1)])
            for p, q in combinations(labels, 2)
            if p * q % m
        ]
    for n, terms in targets:
        norm = Fraction(1)
        vals = [[0] * degree(k) for f, k, log in modes.values()]
        assert sum(w for j, w in terms if j % m == 0) == 0
        for j, w in terms:
            if j % m == 0:
                norm *= Fraction(j) ** (w * degree(m))
                continue
            c, z = coeff(j % m)
            norm *= Fraction(c) ** w
            for row, a in zip(vals, z, strict=True):
                for i, x in enumerate(a):
                    row[i] += w * x
        vec = tuple(map(tuple, vals))
        good = set(units(m))
        for ker, v in zip(modes, vec, strict=True):
            if any(v):
                good.intersection_update(ker)
        record = (norm, vec)
        actual = primitive(m, square(n))
        assert tuple(sorted(good)) == stab(actual)
        assert left.setdefault(record, actual) == actual
        assert right.setdefault(actual, record) == record
        assert (norm == 1 and not any(map(any, vec))) == (
            actual == primitive(m, ((0, 1),))
        )
        histogram[degree(m) // len(good)] += 1
    count = sum(histogram.values())
    return [
        count,
        comb(count, 2),
        len(left),
        len(modes),
        dict(sorted(histogram.items())),
    ]


def support(m, p, q):
    # Recompute the nontrivial components as residue sums for display.
    out = []
    for ker, (f, k, c) in layer(m).items():
        V = [0] * k
        for j, s in ((1, 1), (p * q, 1), (p, -1), (q, -1)):
            r, w = weights(m, j)
            if r % f:
                continue
            val = [0] * k
            val[c[w % f]] = s * ratio(m, r)
            for l in divisors(r):
                if len(divisors(l)) == 2 and f % l:
                    val = [x - val[(i + c[l % f]) % k] for i, x in enumerate(val)]
            V = [x + y for x, y in zip(V, val, strict=True)]
        out.append([f, k, ker, divmod_monic(V, cyclo(k))[1]])
    return out


def run():
    data = {m: compare(m, LABELS) for m in range(2, LIMIT + 1)}
    totals = [sum(t[i] for t in data.values()) for i in range(4)]
    assert totals[:2] == [12795, 567057]
    new = (47, 53, 59, 61, 67, 71)
    targets = list(range(1, 51))
    fresh = [compare(m, targets, True) for m in targets]
    for m in (145, 150, 154, 168, 180, 210, 216, 231):
        fresh.append(
            compare(m, targets + [p * q for p, q in combinations(new, 2)], True)
        )
    return {
        "extended": [sum(v[i] for v in fresh) for i in range(4)],
        "totals": totals,
        "modes": [
            [m, p * q, support(m, p, q)]
            for m, p, q in ((24, 3, 5), (24, 5, 7), (30, 3, 7), (30, 2, 11))
        ],
        "degrees": {m: e for m, e in data.items() if m in (24, 30) or len(e[4]) >= 3},
    }


if __name__ == "__main__":
    replay("niven_characters", run)

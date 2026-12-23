"""Polynomial geometry. Mixed torus degrees, optional residue labels and exact inversion."""

from collections import Counter
from itertools import product
from functools import lru_cache
from math import comb, prod, factorial
from fractions import Fraction


@lru_cache(None)
def simplex(r, degree):
    if r == 0:
        return ((),)
    return tuple(
        (i, *tail) for i in range(degree + 1) for tail in simplex(r - 1, degree - i)
    )


def add(*polys):
    out = Counter()
    for p in polys:
        out.update(p)
    return {a: c for a, c in out.items() if c}


def multiply(p, q):
    out = Counter()
    for a, c in p.items():
        for b, d in q.items():
            out[tuple(i + j for i, j in zip(a, b, strict=True))] += c * d
    return add(out)


def observe(p, r, b, modulus=1):
    """Split by residues, then pair with all independent torus classes through degree b.

    A sparse record contains only occupied residue fibres. Retain the degree-zero mass.
    """
    if b < 0 or modulus <= 0 or r < 1:
        raise ValueError("invalid observer")
    record = {}
    for alpha, c in p.items():
        if len(alpha) != r or any(i < 0 for i in alpha):
            raise ValueError("bad exponent")
        row = record.setdefault(tuple(i % modulus for i in alpha), Counter())
        for beta in simplex(r, b):
            row[beta] += c * prod(x**j for x, j in zip(alpha, beta))
    return record


@lru_cache(None)
def newton(k, a, modulus):
    # Coefficients of binom((t-a)/modulus,k) as rational numbers.
    if not k:
        return (Fraction(1),)
    prev = newton(k - 1, a, modulus)
    return tuple(
        (up - (a + (k - 1) * modulus) * v) / (modulus * k)
        for up, v in zip((0,) + prev, prev + (0,))
    )


def recover(record, modulus=1):
    """Requires sum(floor(alpha_i / modulus)) <= observation order for each term."""
    out = Counter()
    for residue, row in record.items():
        for beta in row:
            factors = [newton(k, a, modulus) for k, a in zip(beta, residue)]
            below = list(product(*(range(k + 1) for k in beta)))
            coefficient = sum(
                row[e] * prod(f[t] for f, t in zip(factors, e)) for e in below
            )
            if coefficient.denominator != 1:
                raise ValueError("incompatible moments")
            for gamma in below:
                exp = tuple(a + modulus * j for a, j in zip(residue, gamma))
                out[exp] += int(coefficient) * prod(
                    comb(k, j) * (-1) ** (k - j) for k, j in zip(beta, gamma)
                )
    return add(out)


def signature(p, b, modulus=1):
    return tuple(
        (a, tuple(row.values()))
        for a, row in sorted(observe(p, 2, b, modulus).items())
        if any(row.values())
    )


def cutoff(b, m):
    delta = {(j * m,): (-1) ** (b + 1 - j) * comb(b + 1, j) for j in range(b + 2)}
    row = observe(delta, 1, b + 1, m)[(0,)]
    assert not any(row[(j,)] for j in range(b + 1))
    first = row[(b + 1,)]
    assert first == m ** (b + 1) * factorial(b + 1)
    return first


def run():
    panels = []
    for degree, max_coeff in ((2, 2), (3, 1)):
        indices = simplex(2, degree)
        observers = ((1, 1), (2, 1), (1, 2), (degree, 1))
        seen = {pair: set() for pair in observers}
        for values in product(range(max_coeff + 1), repeat=len(indices)):
            p = add(dict(zip(indices, values)))
            for b, m in seen:
                seen[b, m].add(signature(p, b, m))
                if degree < m * (b + 1):
                    assert recover(observe(p, 2, b, m), m) == p
        panels.append(
            dict(
                degree=degree,
                total=(max_coeff + 1) ** len(indices),
                classes={
                    f"{b} circles, modulus {m}": len(rows)
                    for (b, m), rows in seen.items()
                },
            )
        )
    limits = [
        dict(b=b, m=m, degree=m * (b + 1), first=cutoff(b, m))
        for b in (0, 1, 2, 12, 14)
        for m in (1, 2, 3)
    ]
    p = {(2, 0): 1, (0, 2): 1}
    q = {(1, 1): 2}
    A = {(6, 0): 1, (0, 6): 1}
    B = {(4, 0): 1, (2, 2): 1, (0, 4): 1}
    assert multiply(A, B) == multiply(p, {(8, 0): 1, (4, 4): 1, (0, 8): 1})
    assert multiply(p, {**B, (2, 2): -1}) == A
    return dict(
        panels=panels,
        cutoff=limits,
        mixed=[observe(f, 2, 2)[(0, 0)][1, 1] for f in (p, q)],
        positive_product=[list(a) for a in sorted(multiply(A, B))],
    )

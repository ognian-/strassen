"""Projective height, square-perimeter harmonics and actual folded ray pairs."""

from collections import Counter
from fractions import Fraction as F
from math import gcd

from ..fiftyseven.movement import read
from ..sixtytwo import waves_prices as wp
from ._write import emit


def aliases(n):
    hits = []
    for y in range(1, n):
        x, r = divmod(2 * n * y, n + y)
        if r:
            continue
        a, b = sorted((n // gcd(n, x), n // gcd(n, y)))
        assert 1 < a < b < 2 * a and gcd(a, b) == 1 and b % 2 == 1 and n % (a * b) == 0
        g = n // (a * b)
        shift = abs(n - x - y)
        assert shift == g * abs(2 * a * a - b * b) and gcd(shift, b - a) == gcd(
            g, b - a
        )
        if x + y < n:
            hits.append((a, b, x, y, shift, gcd(g, b - a)))
    want = [
        (a, b)
        for a in range(2, n + 1)
        if n % a == 0
        for b in range(a + 1, 2 * a)
        if b % 2 and gcd(a, b) == 1 and n % (a * b) == 0
    ]
    assert sorted((a, b) for a, b, *_ in hits) == want
    return hits


def counts(n):
    # Actual projective boundary, proceeding from a corner.
    return [j for j in range(4 * n) if gcd(j, n) == 1]


def angle(n):
    return sum(
        2 * F(n**4 - 6 * n * n * t * t + t**4, (n * n + t * t) ** 2) ** 2 - 1
        for t in range(1, n + 1)
        if gcd(n, t) == 1
    )


def arithmetic(maximum=180):
    # Formal logarithmic derivative. Use integer powers of formal log symbols
    # replaced by the corresponding valuation vector (one coordinate per prime).
    basis = []
    table = {}
    t = {}
    spectral = {}
    for n in range(1, maximum + 1):
        div = [d for d in range(1, n + 1) if n % d == 0]
        if len(div) == 2:
            basis.append(n)
        val = Counter()
        m = n
        for p in basis:
            while not m % p:
                val[p] += 1
                m //= p
        assert m == 1
        height = len(counts(n)) // 4
        table[n] = height
        row = {
            p: height * val[p] - sum(t[d].get(p, 0) * table[n // d] for d in div[:-1])
            for p in basis
        }
        t[n] = {p: v for p, v in row.items() if v}
        assert t[n] == ({next(iter(val)): n - 1} if len(val) == 1 else {})
        # Recover k=1 using the divisor sum from the primitive clock.
        spectral[n] = int(n == 1) - sum(spectral[d] for d in div[:-1])
        direct = 0
        for k in (1, 2, 7):
            # direct DFT by summing the polynomial at a primitive root
            import cmath

            v = sum(cmath.exp(2j * cmath.pi * k * j / n) for j in counts(n)) / 4
            direct = max(
                direct, abs(v - sum(d * spectral[n // d] for d in div if k % d == 0))
            )
        assert direct < 1e-8
    # Independently infer the first side-frequency from H*(1/zeta(s−1)).
    held = [77, 121, 143, 169, 180]
    ans = {}
    other = {}
    for n in range(1, maximum + 1):
        other[n] = table[n] - sum(
            (n // d) * other[d] for d in range(1, n) if n % d == 0
        )
        assert other[n] == spectral[n]
        if n in held:
            ans[str(n)] = [4 * table[n], t[n], other[n]]
    a, b, c = map(angle, (2, 3, 6))
    assert a * b != c
    return {
        "shells": maximum,
        "return": ans,
        "angle": list(map(str, (a, b, c, c - a * b))),
    }


def movement(c):
    charge = Counter()
    mid = [set(), set()]
    ends = [set(), set()]
    seam = set()
    for (a, r), (b, t) in zip(wp.arcs(1), wp.arcs(c), strict=True):
        assert r == t and b - a == c - 1
        seam.update(range(a, b))
        seam.update(range(a + r, b + r))
        for j in range(30):
            p, q = wp.cell(a, r, j), wp.cell(b, r, j)
            for i, (l, h, m) in enumerate((p, q)):
                ends[i].update((l, h))
                if m % 2:
                    mid[i].add((l + h) // 2)
            tag = "same" if p == q else "moved"
            if r == wp.R:
                assert (p == q) == ((j - a) % 30 >= c - 1)
            if p != q:
                delta = ((q[0] - p[0]) + (q[1] - p[1])) // 30
                assert delta in (1, 2) and min(p[2], q[2]) >= 521
                charge[f"step{delta}"] += 1
                if delta == 2:
                    charge[f"odd{delta}"] += p[2] % 2
            charge.update({tag: 1, tag + "_pairs": p[2] // 2, tag + "_mids": p[2] % 2})
    assert len(mid[0] & mid[1]) == charge["same_mids"]
    common = charge["same_pairs"] - charge["same"] - 8
    gap = charge["moved_pairs"] - charge["moved"]
    base = charge["moved_pairs"] + charge["moved_mids"] + charge["moved"] + c - 1
    return {
        "cells": charge,
        "extra_linear": gap,
        "extra_point": [base + 24, base + 8],
        "free": charge["same"] - 4,
        "signed_rank": [common + gap, common, common + 2 * gap],
        "endpoints": len(ends[0] | ends[1]),
        "fits": 5280 + len(seam) + 16,
        "point_after_storage": c - 1 + len(mid[0] - mid[1]),
        "pair_code": wp.mask_check(),
    }


def run():
    old = read("waves_prices", 62)
    one = movement(2)
    assert all(
        one[k] == old[k]
        for k in ("extra_linear", "extra_point", "pair_code", "signed_rank")
    )
    counts = [1 + 2 * len(aliases(r)) for r in range(1, 181)]
    assert counts[-1] == 9 and aliases(15)[0][5] == 1 and aliases(30)[0][5] == 2
    return {
        "nullity": counts,
        "examples": [[r, aliases(r)] for r in (15, 30, 180)],
        "board": arithmetic(),
        "two": movement(3),
        "one": one,
    }


if __name__ == "__main__":
    emit(run)

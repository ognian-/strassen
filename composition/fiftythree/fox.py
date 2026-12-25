"""Classify every seven-element purchase and every zero, one or two bans."""

from fractions import Fraction as Q
from itertools import combinations, groupby
from math import comb

import numpy as np

from ._fox import bank, dot, pool, tops, unpack
from ._levels import spectrum
from .common import old, past


def measurements(C, D):
    B, A, S = bank()
    # Optional readings can never be needed to supply a strict maximum.
    assert len(tops()) == 4 and all(i < 0 for i, *_ in tops())
    # Independent dominance check on all corners of each top polygon.
    for i, sign, t, P in tops():
        for u in P:
            assert max(abs(dot(g, u)) for g in B + A) == dot(t, u) > 0
    P = pool()
    assert len(P) == comb(36, 7)
    levels = []
    blocks = []
    for price, entries in groupby(D, key=lambda r: r[0]):
        Q0 = P
        tests = []
        for p, M, r, u, i, b, h in entries:
            y = [abs(dot(f, u)) for f in B + A]
            den = max(y)
            assert den == max(y[: len(B)])
            higher = [p.denominator * z > p.numerator * den for z in y]
            assert sum(higher[: len(B)]) == b
            assert h == sum(1 << j for j, z in enumerate(higher[len(B) :]) if z)
            assert M == h & ~S[i] and r == 7 - b - (h & S[i]).bit_count()
            yes = np.bitwise_count(P & M) >= r
            N = int((~yes).sum())
            if N:
                tests.append([M, r, list(map(str, u)), i, b, h, N])
                P = P[yes]
        if tests:
            blocks.append(Q0)
            levels.append([str(price), len(Q0) - len(P), len(Q0), tests])
        if not len(P):
            break
    assert not len(P)
    records = []
    for k in range(3):
        for ban in combinations(range(36), k):
            mask = sum(1 << j for j in ban)
            for i in reversed(range(len(blocks))):
                U = blocks[i]
                if not mask or ((U & mask) == 0).any():
                    break
            W = U[(U & mask) == 0]
            assert len(W)
            core = int(np.bitwise_and.reduce(W))
            possible = int(np.bitwise_or.reduce(W))
            records.append(
                [ban, i, len(W), unpack(core), unpack(possible), unpack(int(W[0]))]
            )
    by = {tuple(q): i for q, i, *_ in records}
    assert Q(levels[by[4,]][0]) == Q(past(51, "fox")["bound"])
    for q in old("fox")["answers"]:
        assert Q(levels[by[q["missing"],]][0]) == Q(q["price"])
    return {"counts": C, "levels": levels, "bans": records}


def run(times, inputs):
    return measurements(*spectrum())

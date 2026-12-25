"""Minimum public addresses preserving the price at one or all state limits."""

import json
from functools import cache
from itertools import combinations
from math import prod

from ._installs import PAIR
from .common import past


@cache
def one(rows):
    cells = sorted(set.union(*(set(X) for X, k in rows)))
    for n in range(max(k for X, k in rows), len(cells) + 1):
        possible = [
            V
            for V in combinations(cells, n)
            if all(len(set(V) & X) >= k for X, k in rows)
        ]
        if possible:
            fixed = set.intersection(*map(set, possible))
            return n, len(possible), possible[0], sorted(fixed)
    raise AssertionError


def preserve(P, series, threshold=10):
    D = {}
    for L in series:
        k = min(threshold, min(map(len, L)))
        if k:
            for X in L:
                D[X] = max(D.get(X, 0), k)
    W = {}
    for X, h in D.items():
        (dest,) = {(t, P[t][i][j]) for t, i, j in X}
        W.setdefault(dest, set()).add((X, h))
    groups = []
    for d, rows in sorted(W.items()):
        groups.append([d, *one(frozenset(rows))])
    return sum(a[1] for a in groups), prod(a[2] for a in groups), groups


def run(times, inputs):
    panel = json.loads((inputs / "editsets.json").read_text())
    P = {t: H for x, t, n, G, H, k in past(32, "fold")["literal"]}
    reference = []
    # Remove the impossible budget and zero-price installations only.
    for T in panel:
        Z = [tuple(frozenset(map(tuple, Q[0])) for Q in R) for R in T if R]
        if len(Z) > 1:
            reference.append(Z)
    assert len(reference) == 8 and all(A == reference[0] for A in reference)
    Z = reference[0]
    costs = []
    for prefix in [True, False]:
        L = [
            tuple(frozenset(x for x in Q if not prefix or x[1] < 246) for Q in T)
            for T in Z
        ]
        values = []
        for i, H in enumerate(L):

            def charge(mask, H=H):
                return min(len(Q - set(mask)) for Q in H)

            values.append(
                [
                    i,
                    [charge(R) for R in ([], PAIR[:1], PAIR[1:], PAIR)],
                    preserve(P, [H]),
                ]
            )
        all_caps = [preserve(P, L, h) for h in range(1, 11)]
        common = [preserve(P, L[max(0, b - 1) : b + 1]) for b in range(10)]
        costs.append(
            {"prefix": prefix, "values": values, "common": common, "all": all_caps}
        )
    return {"counts": list(map(len, Z)), "costs": costs}

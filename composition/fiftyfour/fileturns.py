"""Supplementary exact tests on the Euler fibres, with no change to file pricing."""

from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import pairwise
from math import comb, factorial, prod

import sympy as sp

from ._files import source
from ._fileturns import NAME, delta, extremum, runs, score


def moments(data):
    """Count uniform endpoint-fixed trails and compute two exact score moments.

    For nonzero turns require sufficient unused degree to leave every interior
    vertex present after contracting up to two turns.
    """
    seq = runs(data)
    end = seq[-1]
    nu = Counter(pairwise(seq))
    s = Counter(seq)
    slack = {b: s[b] - 1 for b in s}
    vertices = sorted(set(seq) - {end})
    lap = sp.Matrix(
        [[s[a] if a == b else -nu[a, b] for b in vertices] for a in vertices]
    )
    tree = int(lap.det(method="domain-ge"))
    adj = tree * lap.inv(method="DM")
    if lap * adj != tree * sp.eye(len(vertices)):
        raise AssertionError("inverse")
    co = {
        (a, b): int(adj[i, j])
        for i, a in enumerate(vertices)
        for j, b in enumerate(vertices)
    }

    def h(turn, other):
        _, b, c = turn
        u, v, _ = other
        return (
            co.get((b, u), 0)
            - co.get((b, v), 0)
            - co.get((c, u), 0)
            + co.get((c, v), 0)
        )

    def single(t):
        return tree + h(t, t)

    def double(t, u):
        return single(t) * single(u) - h(t, u) * h(u, t)

    counts, rem = divmod(
        tree * prod(factorial(k) for k in slack.values()),
        prod(factorial(n) for n in nu.values()),
    )
    if rem:
        raise AssertionError("nonintegral count")
    loops = Counter(a for a, b in pairwise(data) if a == b)
    counts *= prod(comb(n + slack[b], n) for b, n in loops.items())

    turns = {
        (a, b, c): delta(a, b, c)
        for a, b in nu
        if a in NAME and b in NAME
        for c in NAME
        if nu[b, c] and delta(a, b, c)
    }
    if any(slack[b] < 3 for _, b, _ in turns):
        raise ValueError("need residual degree after contractions")
    mean = diagonal = adjacent = separate = Fraction(0)
    for t, w in turns.items():
        a, b, c = t
        ways = nu[a, b] * nu[b, c]
        number = Fraction(ways * single(t), tree * slack[b])
        mean += number * w
        diagonal += number * w * w
        for u, v in turns.items():
            i, j, k = u
            # Disjoint arc pairs. Count ordered choices of distinct original arcs.
            left = nu[i, j] - int((i, j) in ((a, b), (b, c)))
            right = nu[j, k] - int((j, k) in ((a, b), (b, c)))
            price = tree * tree * slack[b] * (slack[j] - int(j == b))
            separate += Fraction(w * v * ways * left * right * double(t, u), price)
            # One overlapping arc, either order. The second shortcut starts at a.
            if (i, j) == (b, c):
                adjacent += Fraction(
                    2 * w * v * ways * right * double(t, (a, c, k)), price
                )
    return counts, tree, mean, diagonal + adjacent + separate - mean * mean


def rational(f):
    return [f.numerator, f.denominator]


def run(times, inputs):
    result = {}
    for t in (2, 3):
        for g in (10, 11, 12):
            data = source(t, g)
            n, tree, mean, var = moments(data)
            obs = score(data)
            ends = []
            for z in (1, -1):
                bound, splices, trail = extremum(data, z)
                ends.append([bound, splices, sha256(trail).hexdigest()])
            if not (ends[0][0] <= obs <= ends[1][0] and var >= 0):
                raise AssertionError("invalid score range")
            result[f"{t}.{g}"] = {
                "original": obs,
                "euler": score(source(t, g, "euler")),
                "extrema": ends,
                "tree": tree,
                "cardinality_bits": n.bit_length(),
                "mean": rational(mean),
                "variance": rational(var),
                "two_sided_bound": rational(min(Fraction(1), var / (obs - mean) ** 2))
                if obs != mean
                else [1, 1],
            }
    return {
        "statistic": "Square minus line hits at changes of run over named triples. Fixed endpoints and all directed byte transitions.",
        "extrema_columns": "score zero-price splices witness_sha256",
        "law": "Uniform over distinct byte streams. Fractions as numerator denominator. Bound by second moment.",
        "files": result,
    }

"""Tail envelopes for mixed sections and higher-rank component cuts."""

from collections import Counter
from fractions import Fraction as F
from itertools import product

from ..twentyeight import square
from .common import old


def components():
    patterns = list(product(range(2), repeat=3))[1:]

    def dot(u, v):
        return sum(i * j for i, j in zip(u, v))

    dirs = list(product(range(-3, 4), repeat=3))
    zeros = {tuple(int(dot(d, v) != 0) for v in patterns) for d in dirs} - {(0,) * 7}
    deleted = {
        tuple(int(dot(d, v) == b) for v in patterns) for d in dirs for b in (1, 2, 3)
    }
    cuts = {
        tuple(2 * i + j * (1 - 2 * i) for i, j in zip(u, v))
        for u in deleted
        for v in zeros
    }
    assert len(cuts) == old("square")["cube"]["cuts"]
    out = []
    for rank in range(1, 8):
        survivors = [
            v
            for v in product(range(3), repeat=7)
            if all(dot(d, v) <= 2 * (sum(v) - rank) for d in cuts)
        ]
        low = min(map(sum, survivors), default=None)
        out.append(
            [
                rank,
                low,
                sorted(Counter(map(sum, survivors)).items()),
                [v for v in survivors if sum(v) == low],
            ]
        )
    return out


def envelope(P):
    assert len(P) == 18 and min(P) > 0
    ratios = [F(P[j], P[j - 1]) for j in range(1, 18)]
    t, x, y, z, w, v, u = ratios[8:15]
    assert t >= x >= y >= z >= w >= v >= u
    assert all(P[9 - j] * t**j <= P[9] for j in range(2, 10))
    assert all(P[15 + j] <= P[15] * u**j for j in (1, 2))
    return [i for i in range(1, 17) if P[i] ** 2 < P[i - 1] * P[i + 1]]


def run(times, inputs):
    panel = old("wires")
    assert len(panel["search"]["hits"]) == 6 and not panel["mixed"]["failures"]
    assert square.run({}, inputs)["control"] == [44, 56]
    tests = []
    for m in range(1, 1 << 10):
        P = [2] * 18
        for j, k in enumerate([*range(8), 16, 17]):
            if m >> j & 1:
                P[k] = 1
        gaps = envelope(P)
        if gaps:
            tests.append([m, gaps])
    return dict(
        mixed=len(panel["mixed"]["rows"]),
        accepted=panel["mixed"]["accepted"],
        tails=len(tests),
        examples=tests[:5],
        components=components(),
    )

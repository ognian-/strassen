"""Inverse of three measured traces and controls on disconnected exposures."""

import argparse
import json
from fractions import Fraction as Q
from itertools import pairwise, product
from math import gcd
from pathlib import Path

from .measured import TICKS, phase


def traces(profile):
    return [1 + 2 * c + 5 * r for c, r in pairwise(profile)]


def inverse(readings):
    """Recover q and all supplied split masses, assuming exact single-arc data."""
    x, y, z, *_ = [Q(t) - 1 for t in readings]
    q = max((2 * x - 5 * y) / 4, (12 * x - 5 * y) / 49)
    j = (x - 2 * q) / 5
    k = (y - 2 * j) / 5
    if z != 2 * k + 5 * max(0, 2 * k - j):
        q = (x + 5) / 12
    profile = [q]
    for t in readings:
        profile.append((t - 1 - 2 * profile[-1]) / 5)
    return profile


def masses(a, q):
    """Measure labelled cylinders from their endpoints without a gap formula."""
    edges = sorted({(x - i * a) % 1 for x in (0, q) for i in range(4)} | {0, 1})
    totals = [Q(0)] * 4
    for left, r in pairwise(edges):
        for i in range(4):
            if (left + i * a) % 1 >= q:
                break
            totals[i] += r - left
    return totals


def pair(a, b, sharp):
    h = 1 - 2 * b
    e = 8 * (b - a) / 155 if sharp else 4 * (b - a) / 37
    q = 1 - b + e / 2
    small = masses(a, q - e * (Q(113, 8) if sharp else Q(25, 4)))
    large = masses(b, q)
    assert large == [q, h + e, e, e / 2]
    assert small[1:] == [h + e + e * (Q(19, 4) if sharp else Q(5, 2)), 0, 0]
    assert all(inverse(traces(c)) == c for c in (small, large))
    difference = [v - u for u, v in zip(traces(small), traces(large), strict=True)]
    delta = 9 * e / 2
    assert difference == ([delta, -delta, delta] if sharp else [0, 0, delta])
    return {
        "a": a,
        "b": b,
        "e": e,
        "17": small,
        "29": large,
        "trace_difference": difference,
    }


def runs(m):
    """Signed run counts for a hidden prefix of m traces. Each run ends in zero."""
    d = [(-2) ** i * 5 ** (m - i) for i in range(m + 1)] + [0, 0]
    counts = [x - 2 * y + z for x, y, z in zip(d[:-2], d[1:-1], d[2:], strict=True)]
    profiles = []
    sizes = []
    for sign in (1, -1):
        nums = [max(0, sign * t) for t in counts]
        sizes.append(sum((i + 2) * t for i, t in enumerate(nums)))
        profiles.append(
            [
                sum(max(0, i + 1 - j) * t for i, t in enumerate(nums))
                for j in range(m + 2)
            ]
        )
    assert [a - b for a, b in zip(*profiles, strict=True)] == d[:-1]
    u, v = map(traces, profiles)
    assert u[:m] == v[:m] and u[m] != v[m]
    return {"multiplicities": counts, "period": max(sizes), "difference": d[:-1]}


def cyclic_law(word):
    """All positive first return lengths of the active cells (zeros)."""
    zeros = [i for i, v in enumerate(word) if not v]
    if not zeros:
        return 0, 0
    lengths = [b - a for a, b in pairwise(zeros + [len(word) + zeros[0]])]
    return sum(t > 1 for t in lengths), len(set(lengths))


def finite(n):
    # A single active component includes cycles having just one inactive cell.
    best = {}
    for word in product((0, 1), repeat=n):
        k, _ = cyclic_law(word)
        if k:
            v = max(
                cyclic_law([word[(j * step) % n] for j in range(n)])[1]
                for step in range(1, n // 2 + 1)
                if gcd(n, step) == 1
            )
            assert v <= 3 * k
            best[k] = max(v, best.get(k, 0))
    return best


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    opt = parser.parse_args()
    angles = [[Q(phase(p)[0] + i, TICKS) for i in (0, 1)] for p in (17, 29)]
    result = {
        "phase_box_corners": {
            name: [pair(a, b, sharp) for a, b in product(*angles)]
            for name, sharp in (("tied", False), ("sharp", True))
        },
        "runs": {m: runs(m) for m in range(1, 13)},
        "return_counts_coprime_steps": {n: finite(n) for n in range(2, 14)},
    }
    opt.out.write_text(json.dumps(result, default=str, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()

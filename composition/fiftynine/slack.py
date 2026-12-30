"""Local weight checks, a strict excess bound and simultaneous cost checks."""

from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from math import log2, prod

from .parity import ASKS, LINES, RADII, demands

DELTA = F(9, 1000)
LOW, HIGH = F("2.0800838"), F("2.0800839")
assert LOW**3 < 9 < HIGH**3


def local():
    tags = Counter()
    for p in combinations("abcdefghi", 6):
        alive = [t for t in ASKS if len(set(t) & set(p)) >= 2]
        sites = sorted((set(r) & set(p) for r in RADII), key=len)
        pattern = "".join(str(len(s)) for s in reversed(sites))
        special = pattern == "321"
        if special:
            c = next(iter(sites[0]))
        table = {}
        for t in alive:
            if pattern == "330":
                y = DELTA**3 if t in LINES else F(9)
            elif pattern == "222":
                y = F(1)
            elif t in LINES:
                y = F(8, 3) if c in t else F(9, 64)
            else:
                y = F(9) if set(t) <= sites[2] else (9 * DELTA) ** 3
            table[t] = y
        bins = tuple(sorted(Counter(table.values()).values()))
        tags[pattern, bins] += 1
        for t in combinations(p, 3):
            touched = [ASKS[j] for j in demands(t)]
            val = [table[g] for g in touched]
            assert min(val) >= DELTA**3
            occ = sorted(len(set(t) & s) for s in sites)
            if occ == [0, 0, 3]:
                assert val == [9, 9, 9]
            elif occ == [1, 1, 1] and len(touched) == 3:
                assert prod(val) == 1
            if pattern != "330":
                assert all(table[g] >= F(9, 64) for g in touched if g in LINES)
            for g in touched:
                if g not in LINES and table[g] < 9:
                    assert (
                        pattern != "330"
                        and occ == [0, 1, 2]
                        and table[g] >= (9 * DELTA) ** 3
                    )
    return [[t, b, v] for (t, b), v in sorted(tags.items())]


def shift():
    # A seven-leaf slice has at most six M triples. Each one under 330
    # supplies two exceptional lines at the smallest weight.
    powers = []
    for j in range(7):
        a, b = 6 - j, min(9, 2 * j)
        powers.append(
            (9 * DELTA) ** a * LOW ** (9 - a) * DELTA**b * (LOW / 4) ** (9 - b)
        )
    # For larger slices each extra leaf pays half the loss from the minimum.
    # Prove log2(18/(6w+9d)) + mu - (6/465)*penalty > 1 by powers.
    x = F(9) / (6 * HIGH + 9 * DELTA)
    assert x ** (18 * 465) * LOW ** (9 * (465 - 6)) * min(powers) ** 6 > 1
    assert x ** (2 * 465) * LOW ** (465 - 3) * DELTA**6 > 1
    w = 3 ** (2 / 3)
    a = 0.5 * log2(w)
    penalty = max(a - log2(min(powers)) / 18, (a - log2(DELTA)) / 2)
    return {
        "seven_minimum_j": powers.index(min(powers)),
        "delta": DELTA,
        "maximum_ratio_for_test": F(1, 465),
        "bits_floor": log2(18 / (6 * w + 9 * DELTA)) + a - 6 * penalty / 465,
        "asymptotic": [
            [b, 3 ** (2 / 3 + min(1, log2(6 / b) / log2(3)) / 3)]
            for b in (1, 2, 3, 4, 5, 6)
        ],
    }


def full_mask():
    # The conditional log-gain is positive on the high-side types.
    from math import log

    c = F(3, 8)
    d = F(1, 12)
    loss = 1 - d / 2
    gain = 1 + d
    assert loss**5 * gain**3 > 1
    return {
        "side_cut": c,
        "mix": d,
        "safety": log(float(loss**5 * gain**3)) / 8,
        "exponential_decay": 0.625 - log2(1.5),
        "union_margin": 4 - log(9),
    }


def run(times, inputs):
    return {"parent_weights": local(), "pappus": shift(), "triangle": full_mask()}

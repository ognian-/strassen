"""An all-bit obstruction for a binary digit, and its failure for shortcut parity."""

from fractions import Fraction
from itertools import combinations
from time import perf_counter

import numpy as np

from ._ulamsites import counts, rings
from .ulamfreq import BANDS
from .ulamodd import basis, mask, orbit_matrix

S = tuple(combinations(range(10), 5))
ORBIT, PAIRS, _ = orbit_matrix(5, S)
K = basis(5)
MASKS = [mask(t) for t in S]


def coverage(words):
    orbits = {x for x, w in zip(ORBIT, MASKS, strict=True) if w in words}
    missing = [i for i, (l, r) in enumerate(PAIRS) if not (l in orbits and r in orbits)]
    return {
        "cyclic": len(orbits),
        "oriented_missing": missing,
        "rank": 4 - K[missing, :].rank(),
    }


def circle():
    """All affine cuts of a circular half interval, including ties on its boundary."""
    knots = sorted({Fraction(j, 2 * h) for h in range(1, 10) for j in range(2 * h + 1)})
    words = set()
    for i, b in enumerate(knots[1:]):
        for a in ((knots[i] + b) / 2, b):
            q = 2 * a.denominator
            shift = 2 * a.numerator
            breaks = {
                (side * q // 2 - j * shift) % q for j in range(10) for side in range(2)
            }
            words.update(
                sum(1 << j for j in range(10) if (t + j * shift) % q >= q // 2)
                for t in breaks
            )
    return words


def step(t):
    return (t + (t & 1) * (2 * t + 1)) >> 1


def ideal(s, parity):
    q = 2 ** (s + 1)
    z = np.arange(q)
    if parity:
        for _ in range(s):
            z = step(z)
    else:
        z >>= s
    args = (
        np.arange(q) + np.arange(10)[:, None, None] * np.arange(1, q, 2)[None, :, None]
    )
    return set(map(int, np.flatnonzero(counts(z[args % q].reshape(10, -1)))))


def actual(a, b, c):
    out = {}
    for r, h in rings(a, b, 5):
        labels = (2 * r - 1) ** 2 + c + np.arange(8 * r).reshape(10, h)
        q = (h & -h).bit_length() - 1
        z = labels
        for bit in range(q + 7):
            s = bit - q
            if s >= 4:
                for key, words in ((f"digit{s}", labels >> bit), (f"shortcut{s}", z)):
                    bits = words & 1
                    hist, source = out.setdefault(key, (np.zeros(1024, dtype=int), {}))
                    raw = counts(bits)
                    hist += raw
                    if len(source) < 26:
                        codes = (1 << np.arange(10)) @ bits
                        for mask_id, t, orb in zip(MASKS, S, ORBIT, strict=True):
                            if raw[mask_id] and orb not in source:
                                j = int(np.flatnonzero(codes == mask_id)[0]) + 1
                                source[orb] = [r, j, t]
            if bit < q + 6:
                z = step(z)
    result = {}
    for key, (hist, source) in out.items():
        P = [
            sum(int(hist[i]) for i, t in zip(MASKS, ORBIT, strict=True) if t == x)
            for pair in PAIRS
            for x in pair
        ]
        row = coverage(set(np.flatnonzero(hist)))
        row["weight"] = int(hist[MASKS].sum())
        row["counts_in_pair_order"] = P
        row["first_examples"] = {
            "".join(map(str, k)): v for k, v in sorted(source.items())
        }
        result[key] = row
    return result


def run(times, inputs):
    result = {}
    words = circle()
    result["circle"] = {
        **coverage(words),
        "missing_weight_five": [
            t for t, w in zip(S, MASKS, strict=True) if w not in words
        ],
    }
    result["ideal"] = {}
    for s in range(7):
        a = ideal(s, False)
        b = ideal(s, True)
        assert a <= words
        result["ideal"][s] = [coverage(a), coverage(b)]
    for a, b in BANDS:
        stamp = perf_counter()
        for c in (1, 2):
            result[f"{a}/{c}"] = actual(a, b, c)
        times[str(a)] = perf_counter() - stamp
    return result

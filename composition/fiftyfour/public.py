"""Exhaust the two-bit address and reply frontiers under a raw-read error."""

from collections import Counter
from fractions import Fraction as Q

from . import _receivers as rec
from ._sender import schedules


def envelope(rows):
    # Cost for amplitude t in [0,1) is base - t*gain.
    best = {}
    for r in rows:
        gain = r[1]
        if gain not in best or r < best[gain]:
            best[gain] = r
    parts = []
    for c, r in best.items():
        lo, hi = Q(0), Q(1)
        for d, t in best.items():
            if d < c:
                lo = max(lo, Q(r[0] - t[0], c - d))
            elif c < d:
                hi = min(hi, Q(r[0] - t[0], c - d))
        if lo < hi:
            parts.append((lo, r))
    return [[str(q), *r] for q, r in sorted(parts)]


def run(times, inputs):
    budget = {}
    counts = Counter()
    for s in schedules():
        for key, z in rec.evaluate(s):
            rows = budget.setdefault(key, {})
            if z[1] not in rows or z < rows[z[1]]:
                rows[z[1]] = z
            counts[key[0], key[2], key[3]] += 1
    data = []
    trials = {}
    for key, table in sorted(budget.items()):
        noisy, k, h, law = key
        env = envelope(table.values())
        for _, price, _, s, *code in env:
            tag = str([noisy, s, *code])
            if tag not in trials:
                trials[tag] = rec.verify(s, code, noisy)
            high, peak, _, totals = trials[tag]
            assert (
                code[0].bit_count() == k and peak <= h and totals[law] == price and high
            )
        data.append([*key, env])
    return {
        "entries": [[*k, c] for k, c in sorted(counts.items())],
        "menu": data,
        "replays": trials,
    }

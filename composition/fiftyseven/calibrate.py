"""Fit service envelopes to the first physical collection only."""

from collections import defaultdict
from pathlib import Path

from ..fiftysix._menuprofiles import detail

PHYSICAL = Path(__file__).resolve().parents[2] / "artifacts" / "campaign57_verification"
GROUPS = ("life", "concurrency", "order", "both")
MS = 2_000_000  # All gains in this panel count half-nanoseconds.


def gain(pair, common):
    charge = sum(row[0] for row in pair)
    return tuple(
        (charge if common else 2 * py) - 2 * (c + load) for py, c, load, *_ in pair
    )


def key(i, n, group):
    return (
        n,
        i % 2 if group in ("concurrency", "both") else -1,
        (i // 3) % 2 if group in ("order", "both") else -1,
    )


def fit(runs):
    data = []
    for common in (False, True):
        for group in GROUPS:
            samples = defaultdict(list)
            for i, (n, pair, *_) in enumerate(runs):
                samples[key(i, n, group)].append(gain(pair, common))
            for k, slots in sorted(samples.items()):
                lo = min(map(min, slots))
                hi = max(map(max, slots))
                diameter = max(abs(x - y) for x, y in slots)
                margin = max(
                    max(0, lo - x, y - hi) for pair in slots for x, y in [sorted(pair)]
                )
                assert margin == 0 and 0 <= diameter <= hi - lo
                data.append([int(common), group, list(k), len(slots), lo, hi, diameter])
    return data


def run(times, inputs):
    result = detail(PHYSICAL / "menuclock.a.json")
    runs = result["timers"]["runs"]
    return {
        "units": "half ns",
        "envelopes": fit(runs),
        "purchase_ns": [[r[3], r[4]] for r in runs],
    }

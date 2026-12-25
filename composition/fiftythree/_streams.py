"""Materialize the exact ordered Pascal envelopes."""

from collections import defaultdict

from ..fortythree import slopes


def source(times, inputs):
    logs = defaultdict(list)

    def collect(n, mode, lo, hi, r, h):
        active = True
        for j, (a, b) in enumerate(lo + hi):
            assert (int(a), int(b)) == (a, b)
            logs[n, mode].append((int(a), int(b), active))
            active = active and (a * r + b < h if j < len(lo) else a * r + b <= -h)

    slopes.run(times, inputs, True, collect)
    return dict(logs)

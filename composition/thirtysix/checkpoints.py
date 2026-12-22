"""One optional batching date on an already certified codebook."""

from .common import get
from itertools import combinations


def run(times, inputs):
    result = []
    for q, common, cap, n, cost, group, _ in get("codes", inputs):
        assert len(group) == 8
        words = [tuple(w) for _, w in group]
        trials = []
        for d in range(1, min(map(len, words))):
            # Charge a setup for each transmitting prefix. Two different
            # prefixes may pair once if the physical next symbol agrees.
            bins = {}
            for w in words:
                bins.setdefault(w[d], set()).add(w[:d])
            pairs = []
            for x, p in sorted(bins.items()):
                seq = sorted(p)
                pairs.extend([x, a, b] for a, b in zip(seq[::2], seq[1::2]))
            starts = sum(map(len, bins.values()))
            trials.append([d, starts, starts - len(pairs), pairs])
        checks = 0
        for w, v in combinations(words, 2):
            for lost in range(-1, min(len(w), len(v))):
                assert (
                    sum(a != b for k, (a, b) in enumerate(zip(w, v)) if k != lost) >= 3
                )
                checks += 1
        result.append(
            [
                q,
                common,
                cost,
                checks,
                trials,
                min(cost + r[2] for r in trials),
                max(len(r[3]) for r in trials),
            ]
        )
    return result

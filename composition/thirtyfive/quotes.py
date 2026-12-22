"""One offered switch following a completed switch."""

from .common import get


def run(times, inputs):
    panel = get("disclosure")["incidence"]
    rows = []
    for i, second, first, rate, fixed, other, late, public in panel:
        groups = [
            [j for j, y in enumerate(first) if y == x] for x in sorted(set(first))
        ]
        choices = []
        for g in groups:
            f = first[g[0]]
            price = max(second[j] for j in g)
            choices.append([g, f, price, min(price, rate) + f])
        delay = max(t[3] for t in choices)
        # One fee before learning the quote and after seeing f.
        # A policy may decline the contract without acquisition.
        threshold = late - delay
        assert threshold >= 0 and delay >= public
        rows.append([i, first, second, rate, late, public, threshold, choices])
    return rows

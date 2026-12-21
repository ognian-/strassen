"""Charge a dedicated owner across the full program for both axes."""

from ..twentyeight import steering as s
from .common import earlier


def compact(groups):
    # Four cheap features of the actual schedules, excluding spectral fits.
    rows = [[r[:5] for r in g] for g in groups]
    return s.fit(rows) + [0] * (len(next(iter(groups))[0]) - 5)


def run(times, inputs):
    panel = earlier("steering")
    prior = panel["cold"]["front"]
    full = s.train(15, prior, panel["cold"]["prices"])
    fold = s.train(15, prior, panel["cold"]["prices"], project=compact)
    assert len(full["prices"]) == 44424 and full["prices"] == fold["prices"]
    return dict(
        front=full["front"],
        folded=fold["front"],
        hist=full["hist"],
        examples=full["examples"],
    )

"""Reloads at peak fifteen on two orders per signed completion."""

from ..thirtyfour.compiler import c, live, solve, obstruction
from ..thirtytwo.steering import spill
from .common import past


def run(times, inputs):
    result = []
    prev = past(34, "compiler")
    for (tag, cut, plan), (_, _, i, arms) in zip(
        c.schedules(), prev["rows"], strict=True
    ):
        assert obstruction(plan, 0)[0] == prev["certificates"][i][0]
        offers = []
        for path in [arms[0][-1], solve(plan, 0, {}, True, True)[-1]]:
            p, _ = c.replay(plan, path)
            assert live(p) == 17
            n, (_, _, first, log) = spill(p, 15, True, (-1, -1))
            assert all(len(q[-1]) <= 15 for q in log)
            assert n >= 2
            offers.append(
                [
                    n,
                    list(path),
                    first,
                    [[j, *r[:3]] for j, r in enumerate(log) if any(r[:3])],
                ]
            )
        result.append([tag, i, min(offers)])
    return result

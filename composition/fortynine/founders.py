"""Frozen A27 leave-one-out policy. Report all acquisitions independently."""

from .common import old, past


def run(times, inputs):
    data = past(47, "founders")["rows"]
    log = []
    for reward, tests, ref in old("founders"):
        details = []
        for (i, h, k, bill, all_in, second, keep), r in zip(tests, data):
            assert i == r[0]
            x = r[-1][0]
            gain = reward * x[1] - x[3] - x[5]
            assert (
                gain == all_in
                and second == int(x[-1][k] <= h)
                and keep == int(max(x[-1]) <= h)
            )
            assert bill == gain * keep - 1 - second
            details.append(
                [i, 1, second, keep, bill, bill - all_in, max(0, gain) - bill]
            )
        log.append(
            [
                reward,
                details,
                [sum(y) for y in zip(*(x[1:] for x in details))],
                min(x[5] for x in details),
            ]
        )
    return log

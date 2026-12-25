"""Two disjoint path schedules and horizon-dependent cache purchases."""

import json

from ..fortyfive.exchange import run as price
from .common import past


def bill(r):
    n, probe, *_ = r
    sample = r[8:16]
    assert sample[0] == 256 and sample[1] <= 32768 and sample[-2:] == [0, 0]
    out = []
    for j, h in enumerate((2, 12, 20)):
        d = r[2 + j]
        for k, cap in enumerate((262144, 1048576)):
            limit, peak, slots, dups, setup, x, y, z = r[16 + 8 * k : 24 + 8 * k]
            b = (x, y, z)[j]
            assert limit == min(n, cap // 128) and 0 < peak <= cap
            assert slots <= dups and slots + dups <= 8 * limit
            assert sample[3] <= dups
            gate = sample[3] >= 512
            # Reuse the full build already paid by the full pilot.
            yes = h * (r[2] - x) > 2 * setup
            small = sample[3] > 0 and (h - 2) * (probe - sample[5]) > 2 * sample[4]
            full = setup + (r[2] + b if yes else x + d)
            little = probe + sample[4] + sample[5] + (setup + b if small else d)
            out.append(
                [
                    h,
                    cap,
                    8 * h * n,
                    h * dups,
                    r[5 + j],
                    gate,
                    yes,
                    small,
                    d,
                    b + setup,
                    full,
                    little,
                ]
            )
    return out


def run(times, inputs):
    logs = []
    best = price(
        times,
        inputs,
        margin=0,
        directory="fiftythree",
        tight=True,
        fifth=logs,
        depth=6,
        counters=65,
        prefix_limit=None,
    )
    assert json.loads(json.dumps(best)) == past(50, "exchange")["results"]
    out = []
    for case, n, rounds, *data in logs:
        L = []
        assert len(data) == 64 and rounds >= 20
        for r in (data[:32], data[32:]):
            L.append([r, bill(r)])
        assert n == sum(z[0][0] for z in L)
        out.append([case, rounds, L])
    return out

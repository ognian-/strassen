"""Joint return order and integer retention, priced backwards at deadlines."""

from ..thirty.common import earlier
from ..twentynine.returns import b
from ..thirtytwo.common import old
from ..thirtytwo.returns import solve
from .common import get
from itertools import combinations


def run(times, inputs):
    result = []
    for row, ref, control in zip(
        b.get("boxes")["rows"],
        earlier("boxes")["rows"],
        old("returns")["boxes"],
        strict=True,
    ):
        pool = {k: v for k, v, *_ in ref[-1]["trace"]}
        from ..thirtytwo.common import prev

        peak, _, cost, *_ = prev("returns")[len(result)]
        initial = row[6]
        assert peak == control[0] and solve(initial, pool, peak)[0] == cost
        deadlines = sorted({t for t, v in initial})
        idx = [j for j, (t, v) in enumerate(initial) if t != deadlines[-1]]
        options = []
        for i, j in combinations(idx, 2):
            seq = [
                (deadlines[deadlines.index(t) + 1] if a in (i, j) else t, v)
                for a, (t, v) in enumerate(initial)
            ]
            fee = 1 if seq[i][0] == seq[j][0] else 2
            for h in range(max(pool.values()), peak + 1):
                ans = solve(sorted(seq), pool, h)
                if ans is not None:
                    options.append([h, fee + ans[0], i, j, fee, ans[0], ans[1]])
        result.append(
            [
                peak,
                cost,
                len(options),
                get("returns")[len(result)][3][:5],
                *[
                    min((v for v in options if v[4] == fee), key=key, default=None)
                    for fee in (1, 2)
                    for key in (lambda v: v[:2], lambda v: v[:2][::-1])
                ],
            ]
        )
    return result

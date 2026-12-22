"""Two deployments with separate service tariffs and one purchased bank."""

from .common import past
from itertools import product


def run(times, inputs):
    cases = [s for i, j, ref, s in past(36, "faces") if i in (15, 47) and j == 0]
    assert len(cases) == 2
    plans = []
    for options in cases:
        panel = {}
        for c, r in product(range(7), repeat=2):
            costs = {}
            for mask, base, bank, *_ in options:
                fee = (
                    0 if mask == 15 else c + r if mask.bit_count() in (1, 3) else 2 * c
                )
                costs[bank, mask] = min(
                    costs.get((bank, mask), (1000, 0)), (2 * base + fee, mask)
                )
            panel[c, r] = costs
        plans.append(panel)
    out = []
    for weight in [1, 2, 3]:
        rows = []
        for (u, s), (v, t) in product(*[x.items() for x in plans]):
            own = weight * min(s.values())[0] + (4 - weight) * min(t.values())[0]
            common = min(
                [weight * s[b][0] + (4 - weight) * t[b][0], b, s[b][1], t[b][1]]
                for b in s.keys() & t.keys()
            )
            alt = min(
                (
                    [weight * x[0] + (4 - weight) * y[0], b, m, n]
                    for (b, m), x in s.items()
                    for (d, n), y in t.items()
                    if b == d and (m ^ n).bit_count() == 1
                ),
                default=None,
            )
            rows.append(
                [
                    common[0] - own,
                    u,
                    v,
                    own,
                    common,
                    alt,
                    max(0, common[0] - alt[0]) if alt else 0,
                ]
            )
            if u == v:
                assert own == common[0]
        out.append([weight, sum(r[0] > 0 for r in rows), max(rows), rows])
    return out

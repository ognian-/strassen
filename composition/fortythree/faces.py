"""Reserve a single toggle across three services at different prices."""

from ..fortyone.common import past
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

    from .common import get

    # All tariffs are monotone, so (6,6) is a simultaneous worst reply.
    U = plans[0][6, 6]
    out = []
    for u, v, _, early, late, _ in get("faces"):
        S, T = plans[0][tuple(u)], plans[1][tuple(v)]
        bids = []
        for k in S.keys() & T.keys():
            candidates = [
                (z[0], h)
                for h, z in U.items()
                if h[0] != k[0] and (h[1] ^ k[1]).bit_count() <= 1
            ]
            if candidates:
                fee, h = min(candidates)
                bids.append([S[k][0] + T[k][0] + fee, k, h])
        best = min(bids, default=None)
        out.append([u, v, early[0], late[0], best])
    return out

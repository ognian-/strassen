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

    answers = []
    for (u, S), (v, T) in product(*[x.items() for x in plans]):

        def linked(x, y):
            return x[0] == y[0] and (x[1] ^ y[1]).bit_count() <= 1

        bids = []
        for key, (a, _) in S.items():
            for mid, (b, _) in T.items():
                if not linked(key, mid):
                    continue
                reserve = []
                for U in plans[0].values():
                    reserve.append(min(z[0] for t, z in U.items() if linked(mid, t)))
                if mid not in S:
                    continue
                lock = [U[mid][0] for U in plans[0].values()]
                bids.append(
                    [
                        key == mid,
                        a + b,
                        max(reserve),
                        max(lock),
                        key,
                        mid,
                        sum(reserve),
                        sum(lock),
                    ]
                )

        def best(mode):
            return min(
                (p[1] + p[2 if mode == "last" or mode == "either" and p[0] else 3], p)
                for p in bids
                if mode in ("either", "early") or p[0]
            )

        answers.append([u, v, *[best(t) for t in ("none", "early", "last", "either")]])
    return answers

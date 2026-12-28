"""Find a two-edit obstruction after the initial physical histories."""

from ..fiftyfive._guard import BLOCKS, M, local, resolve, winners
from ..fiftyfive.guardproof import past, profile, schedules, swaps
from ..fortyseven.common import get
from .swaptwo import twice

REQUIRES = ("swapstreams",)


def run(times, inputs):
    result = {}
    for j, (_, _, events, orders, ids) in enumerate(get("swapstreams", inputs)):
        (_, cut, p) = next(iter(schedules()))
        h = past(32, "peak")[0][-1][:]
        seen = set()
        writes = []
        for t, k in enumerate(orders[ids[0]]):
            moved, values = events[k]
            for s in moved:
                assert s - 1 in dict(swaps(p, cut, h))
                h[s - 1], h[s] = h[s], h[s - 1]
                writes.append(s - 1)
            V = profile(p, h)
            assert V.hex() == values
            if tuple(h) in seen:
                continue
            seen.add(tuple(h))
            if "strong" not in result and (strong := twice(V, BLOCKS)):
                result["strong"] = [j, t, values, strong, writes.copy()]
            if "failed" not in result and (pair := local(V, BLOCKS)):
                b = -pair[0][1] // M
                for i, u in swaps(p, cut, h):
                    if not b * M - 1 <= i + 1 <= (b + 1) * M:
                        continue
                    for a, z in swaps(p, cut, u):
                        if not b * M - 1 <= a + 1 <= (b + 1) * M:
                            continue
                        W = profile(p, z)
                        Y = resolve((2, pair), W)[0]
                        if Y != winners(W):
                            result["failed"] = [
                                j,
                                t,
                                values,
                                pair,
                                i,
                                a,
                                W.hex(),
                                Y,
                                winners(W),
                                writes.copy(),
                            ]
                            break
                    if "failed" in result:
                        break
            if len(result) == 2:
                return result
    return result

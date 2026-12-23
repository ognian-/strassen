"""Price every balanced triple at the first viable radius."""

from itertools import combinations

from ..fortythree.search import placements
from .common import get


def hall(tag, groups, quotes, full=False, both=False):

    import numpy as np

    radius = next(z[-1][0][0] for z in get("search") if z[0] == tag)
    logs = []
    reps = {}
    for k, e in sorted(groups.items()):
        reps.setdefault(k[0], (k, e))
    for k, e in groups.items():
        if not any(e):
            reps[k[0]] = k, e
    if full:
        reps = {k: (k, e) for k, e in groups.items() if k[0] in sorted(reps)[1:3]}
    for (n, (c, key)), edit in reps.values():
        rows = list(zip(*(quotes(m) for m, w in key for _ in range(w))))
        masks = [sum(1 << j for j, x in enumerate(r) if x <= radius) for r in rows]
        q, r = divmod(n, 3)
        winners = [None] * 3
        counts = [0] * 3
        for ids in combinations(range(len(masks)), 3):
            M = [masks[i] for i in ids]
            if M[0] | M[1] | M[2] != (1 << n) - 1 or min(v.bit_count() for v in M) < q:
                continue
            data = np.array([rows[i] for i in ids])
            for t in range(3 if r else 1):
                Q = [q + int((i - t) % 3 < r) for i in range(3)]
                if any(
                    M[i].bit_count() < Q[i]
                    or (M[i - 1] | M[i - 2]).bit_count() < n - Q[i]
                    for i in range(3)
                ):
                    continue
                counts[t] += 1
                if full and r and min(data[t]) > radius - 1:
                    continue
                if winners[t] and data.min(axis=0).sum() >= winners[t][0]:
                    continue
                a, b, _ = Q
                cost = np.where(data <= radius, data, 10**6)
                if full and r:
                    cost[t, data[t] > radius - 1] = 10**6
                    if both:
                        for z in range(1, r):
                            h = (t + z) % 3
                            cost[h, data[h] > radius - 1] = 10**6
                dp = np.full((a + 1, b + 1), 10**7, dtype=int)
                dp[0, 0] = 0
                path = []
                for x, y, z in cost.T:
                    T = np.stack(
                        (np.roll(dp, 1, axis=0) + x, np.roll(dp, 1, axis=1) + y, dp + z)
                    )
                    T[0, 0, :] = T[1, :, 0] = 10**7
                    path.append(T.argmin(axis=0))
                    dp = T.min(axis=0)
                if dp[a, b] >= 10**6:
                    continue
                assignment = []
                for u in reversed(path):
                    i = int(u[a, b])
                    assignment.append(i)
                    a -= int(i == 0)
                    b -= int(i == 1)
                assignment = np.array(assignment[::-1])
                assert np.bincount(assignment).tolist() == Q
                z = data[assignment, np.arange(n)]
                assert max(z) <= radius
                cand = [int(z.sum()), ids, Q, assignment.tolist()]
                if winners[t] is None or cand < winners[t]:
                    winners[t] = cand
        logs.append([n, c, edit, counts, winners])
    return [tag, radius, len(groups), logs]


def run(times, inputs):
    return placements(hall)

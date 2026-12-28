"""Price every truthful and corrupted receipt on the original physical service family."""

from collections import Counter

from ..fortyseven.common import get, past
from .causalcode import step

REQUIRES = ("causalcode",)


def checks():
    service = past(54, "dateadvice")
    row = past(53, "batches")["rows"][9]
    W = []
    for d, _, _, target, gaps in service["instances"]:
        entries = []
        batches = [
            [*u, *(b if d < 18 and i >= d else a)]
            for i, (u, a, b) in enumerate(service["service"])
        ]
        for t in range(6, 19):
            debt = 0
            trail = []
            for j, (u, v, x, y) in enumerate(batches):
                if j <= t and j < 18:
                    debt += u + v + int(j < t and j > 0 and v >= u)
                debt += x if j >= t and t < 18 else y
                if j >= 17:
                    trail.append(row["training"] + 2 * debt + int(j >= t))
            assert sum(trail) == target + gaps[t - 6]
            entries.append(trail)
        margins = []
        for costs in zip(*entries, strict=True):
            assert costs[d - 6] == min(costs)
            gap = sorted(costs)[1] - min(costs)
            assert gap > 0
            margins.append(gap)
        W.append(margins)
    return W


def bill(n, words, e, f):
    logs = []
    for d, word in enumerate(words):
        for j in range(-1, n):
            read = word ^ (1 << j) if j >= 0 else word
            clean = tuple(i for i, w in enumerate(words) if w == read)
            spent = tuple(i for i, w in enumerate(words) if (w ^ read).bit_count() == 1)

            def walk(C, S, unused, L, actual=d, damaged=(j >= 0)):
                D = sorted([*C, *S])
                if len(D) == 1:
                    assert actual == D[0]
                    q = len(L)
                    # Under duplicate service only one row can be reused
                    # at the final stop. A reply is damaged in transit.
                    raw = sum(55 if k < actual else 8 for k in L) - 8 * int(actual in L)
                    switch = int(actual != 9)
                    logs.append(
                        (
                            actual + 6,
                            damaged,
                            q,
                            n + q + switch,
                            n + raw + switch,
                            n + 64 * raw + switch,
                        )
                    )
                    return
                a = D[0]
                assert e <= a < 13 - f and actual >= a and (not L or L[-1] <= a)
                walk(*step(C, S, a == actual), unused, (*L, a))
                if unused:
                    walk(*step(C, S, a != actual), False, (*L, a))

            walk(clean, spent, j < 0, ())
    return logs


def run(times, inputs):
    z = get("causalcode", inputs)
    out = []
    for e, f, T in z["windows"]:
        rows = []
        for n, both in enumerate(T):
            for r, case in enumerate(both):
                if case is None:
                    continue
                q, words = case
                L = bill(n, words, e, f)
                assert max(t[2] for t in L) == q
                highest = [max(v) for v in list(zip(*L, strict=True))[2:]]
                assert highest[1] <= n + q + 1
                rows.append(
                    [n, r, len(L), highest, sorted(Counter(t[2] for t in L).items())]
                )
        out.append([e, f, rows])
    return {"margins": checks(), "windows": out}

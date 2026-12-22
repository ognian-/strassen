from ..thirtythree import eml
from itertools import combinations


def fixed(g, data):
    epochs = []
    for (_, start, _, old), (_, end, _, new) in zip(g.events, g.events[1:]):
        if sum(x != y for x, y in zip(old, new)) != 15:
            continue
        last = {x: start for x in old if x is not None}
        assert len(last) == len(set(old) - {None})
        for i, (x, y) in enumerate(g.code[start:end], start + 1):
            if x >= 0:
                for q in (x, y):
                    if q in last:
                        last[q] = i
        demands = {}
        for i in range(start + 1, end + 1):
            mask = sum(1 << j for j, x in enumerate(old) if x in last and last[x] < i)
            demands[mask] = max(demands.get(mask, 0), data["trace"][i])
        epochs.append((old, demands, last, start, end))
    dp = {(0, False): (0, 0, 0, 0, 0, [])}
    for index, (old, D, last, start, end) in enumerate(epochs):
        nxt = {}
        for t in combinations([j for j, x in enumerate(old) if x is not None], 15):
            h = sum(1 << j for j in t)
            peak = max(data["peak"], max(v + (h & m).bit_count() for m, v in D.items()))
            for (prev, paid), (
                writes,
                changes,
                installs,
                burst,
                height,
                path,
            ) in dp.items():
                changed = [
                    j
                    for j in t
                    if not prev >> j & 1 or old[j] != epochs[index - 1][0][j]
                ]
                options = [None]
                if prev and not paid:
                    past, _, expiry, a, b = epochs[index - 1]
                    for j in changed:
                        ready = 1 + old[j] - g.initial
                        for k, x in enumerate(past):
                            if k == j or not prev >> k & 1 or x not in expiry:
                                continue
                            if a < ready < expiry[x] and old[k] != x:
                                options.append([j, ready, expiry[x], x, old[j], k])
                pairmenu = {}
                for a, b in combinations(options[1:], 2):
                    if (
                        a[0] == b[0]
                        or a[-1] == b[-1]
                        or max(a[1], b[1]) > min(a[2], b[2])
                    ):
                        continue
                    p = max(
                        data["trace"][r]
                        + int(a[1] <= r <= a[2])
                        + int(b[1] <= r <= b[2])
                        for r in range(min(a[1], b[1]), max(a[2], b[2]) + 1)
                    )
                    pairmenu.setdefault(p, [a, b])
                for extra, pre in [(0, None), *sorted(pairmenu.items())]:
                    key = h, paid or bool(pre)
                    # A shadow latch holds the previous version through expiry.
                    v = (
                        writes + len(changed) + 2 * bool(pre),
                        changes + int(bool(prev) and h != prev),
                        installs + (h & ~prev).bit_count() + 2 * bool(pre),
                        max(burst, len(changed) - 2 * bool(pre) if prev else 0),
                        max(
                            peak,
                            height,
                            extra if pre else 0,
                        ),
                        path + [[h, changed, pre or []]],
                    )
                    if key not in nxt or v < nxt[key]:
                        nxt[key] = v
        dp = nxt
    return [
        min((v for (k, a), v in dp.items() if a == flag), default=None)
        for flag in (False, True)
    ]


def run(times, inputs):
    return eml.run(times, inputs, fixed)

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
                        if (
                            prev >> j & 1
                            and a < ready <= b
                            and past[j] in expiry
                            and ready < expiry[past[j]]
                        ):
                            options.append([j, ready, expiry[past[j]], past[j], old[j]])
                for pre in options:
                    key = h, paid or bool(pre)
                    # A shadow latch holds the previous version through expiry.
                    v = (
                        writes + len(changed) + bool(pre),
                        changes + int(bool(prev) and h != prev),
                        installs + (h & ~prev).bit_count() + bool(pre),
                        max(burst, len(changed) - bool(pre) if prev else 0),
                        max(
                            peak,
                            height,
                            max(
                                (
                                    data["trace"][r] + 1
                                    for r in range(pre[1], pre[2] + 1)
                                ),
                                default=0,
                            )
                            if pre
                            else 0,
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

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
        epochs.append((old, demands))
    dp = {0: (0, 0, 0, 0, [])}
    for old, D in epochs:
        choices = {}
        for t in combinations([j for j, x in enumerate(old) if x is not None], 15):
            h = sum(1 << j for j in t)
            peak = max(data["peak"], max(v + (h & m).bit_count() for m, v in D.items()))
            choices[h] = min(
                (
                    s + int(bool(g) and h != g),
                    w + (h & ~g).bit_count(),
                    max(b, peak),
                    reads + sum(prev.get(j) != old[j] for j in t),
                    path + [[h, peak, [old[j] for j in t]]],
                )
                for g, (s, w, b, reads, path) in dp.items()
                for prev in [
                    dict(zip([j for j in range(len(old)) if g >> j & 1], path[-1][-1]))
                    if path
                    else {}
                ]
            )
        if not choices:
            return [len(epochs), len(dp), None]
        dp = choices
    return [len(epochs), data["gates"], min(dp.values())]


def run(times, inputs):
    return eml.run(times, inputs, fixed)

"""Separate the signed layouts with a minimum set of addressed incidences."""

from ..forty.common import past
from ..thirtyfive.digits import system


def run(times, inputs):
    from itertools import combinations

    S = sorted(set.intersection(*(set(q["separate"][0]) for q in past(30, "digits"))))
    panels = past(34, "digits")
    out = []
    for e, *_ in past(37, "digits"):
        arrays = []
        sizes = []
        for j in range(360, 400, 2):
            price, n, rows = system(S + e, panels[0]["rows"][j][0])
            sizes.append(price)
            arrays.append([tuple(x < price for x in a) for _, a, b in rows[:429]])
        bank = {}
        for i, row in enumerate(zip(*arrays, strict=True)):
            for j, v in enumerate(zip(*row, strict=True)):
                if len(set(v)) > 1:
                    bank.setdefault(v, []).append((i, j))

        def score(t):
            return len(set(zip(*(v for v in t)))) if t else 1

        hist = []
        for k in range(len(bank) + 1):
            trials = [(score(t), t) for t in combinations(bank, k)]
            hist.append([len(trials), max(trials)[0], sum(z == 20 for z, t in trials)])
            if hist[-1][1] == 20:
                break
        assert hist[-1][1] == 20
        losses = []
        for z, t in trials:
            if z == 20:
                losses.append(
                    [[[bank[v][0], score(set(t) - {v}), len(bank[v])] for v in t]]
                )
        out.append([sizes, [[v, len(t)] for v, t in bank.items()], hist, losses])
    return out

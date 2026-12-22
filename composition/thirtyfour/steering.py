"""Simultaneous changes to a schedule with all product labels retained."""

from ..thirtythree.steering import spill, live, schedules, replay
from .common import past
from itertools import product
from random import Random


def run(times, inputs):
    logs = []
    for (tag, cut, plan), base in zip(schedules(), past(32, "peak"), strict=True):
        path = base[-1]
        h = path[:]
        rng = Random(34)
        candidates = []
        for j in range(121):
            if j:
                for _ in range(2):
                    for step in range(4):
                        i = rng.randrange(len(h) - 1)
                        a, b = h[i : i + 2]
                        if (a <= cut) == (b <= cut) and a not in map(
                            abs, plan["ops"][b - 19][1:]
                        ):
                            h[i : i + 2] = [b, a]
            obj, _ = replay(plan, h)
            cost, (a, b, _, _) = spill(obj, 17)
            candidates.append([cost, live(obj), b - a, spill(obj, 16)[0], h[:]])
        logs.append([tag, candidates])

    def score(ws, rows):
        dif = []
        for t, g in rows:
            x = min(g, key=lambda z: ws[0] * z[1] + ws[1] * z[2])
            dif.append(x[0] - min(r[0] for r in g))
        return [sum(dif), sum(bool(v) for v in dif), len(rows)]

    tests = []
    for axis in (0, 3, 4):
        for v in sorted({k[axis] for k, r in logs}):
            fit = [r for r in logs if r[0][axis] != v]
            test = [r for r in logs if r[0][axis] == v]
            if fit:
                _, w = min(
                    (score(w, fit), w) for w in product((1, 4, 16), range(-2, 3))
                )
                tests.append([axis, v, w, score((1, 0), test), score(w, test)])
    return dict(
        tests=tests,
        logs=[
            [k, len(g), min(g), max(g), min(t[3] for t in g), max(t[3] for t in g)]
            for k, g in logs
        ],
    )

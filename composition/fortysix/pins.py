"""Distance three or explicit collisions. A substitute must preserve laminarity."""

from itertools import combinations

from ..fortyfive.pins import cover, packs
from .common import past


def run(times, inputs):
    z = past(43, "pins")
    A = [[set(t[1]) for t in p["trees"]] for p in z.values()]
    B = [[set(t[1]) for t in s] for s in past(44, "pins")["trees"]]
    panels = []
    for groups in (A, B, A + B):
        bad = [
            [k, i, j, sorted(u ^ v)]
            for k, g in enumerate(groups)
            for (i, u), (j, v) in combinations(enumerate(g), 2)
            if len(u ^ v) < 3
        ]
        panels.append([bad, cover(groups, 3) if not bad else None])
    F = [set(g[:-1]) for _, v in packs()["packs"] for _, g in v]
    plan = past(41, "readers")["plan"]

    def simulate(s):
        seen = set()
        work = 0
        for j, (x, *_) in enumerate(plan):
            new = {i for i, g in enumerate(s) if x in g} - seen
            if len(new) + j > 83:
                return
            for i in sorted(new)[:-1]:
                if not any(
                    all(k == i or v not in g for k, g in enumerate(s)) for v in s[i]
                ):
                    return
            seen |= new
            work += max(0, len(new) - 1)
        return seen, work

    seen, base = simulate(F)
    trials = []
    for s in sum(B, []):
        assert all(not (x & y) or x & y in (x, y) for x, y in combinations(s, 2))
        for lo, hi in [(0, 83), (83, 163), (163, 224)]:
            region = set.union(*F[lo:hi])
            for i in range(lo, hi):
                allowed = s - (region - F[i])
                menu = [x for x, *_ in plan if x in allowed]
                for h in range(1, len(menu) + 1):
                    g = set((menu[:h] + sorted(allowed - set(menu)))[:16])
                    if len(g) < 16:
                        continue
                    r = simulate(F[:i] + [g] + F[i + 1 :])
                    if r and seen <= r[0]:
                        trials.append([r[1], i, sorted(g), sorted(s)])
    return dict(
        panels=panels, base=base, count=len(trials), best=min(trials, default=None)
    )

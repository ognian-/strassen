"""Sharp scaled interval test for a persistent gain on polygon returns."""

from fractions import Fraction as Q
from functools import cache
from itertools import combinations

import numpy as np

from .drift import emit
from .driftaperture import ERROR_SCALE, SCALE, histories, schedules, sensors


@cache
def threshold(rows, ppm):
    """Minimum half-gap over an independent common gain on each history."""
    lo, hi = 10**6 - ppm, 10**6 + ppm

    def side(v):
        best = max(max(lo * (a - b), lo * b - hi * a) for a, b in v)
        p, q = best, 1
        for a, b in v:
            for u, w in v:
                x, y = lo * (u * b - a * w), u + a
                if x * q > p * y:
                    p, q = x, y
        return Q(p, q)

    return min(side(rows), side([(b, a) for a, b in rows])) / (2 * 10**6 * SCALE)


def one(m):
    base, x, y = histories(m, "independent")
    tab = sensors(m)
    result = []
    for ticks in (2, 4):
        panel = [(lift, at) for (c, *_), lift, at in schedules(m, ticks) if c <= 1]
        for k in (0, 1):
            u, v = (np.array(tab[k])[r] for r in (x, y))
            for ppm in (600, 5000):
                result.append(front(ticks, k, base, u, v, ppm, panel))
    return {"m": m, "report": result}


def front(ticks, k, base, u, v, ppm, panel):
    @cache
    def select(at, ceiling):
        # If separate gains cannot meet, neither can a locked gain.
        # Scaled integer ceilings are rounded up and measured in 10^-12 units.
        ok = None
        for t in at:
            a, b = u[t], v[t]
            good = (10**4 * np.abs(a - b) - ppm // 100 * (a + b)) <= 2 * 10**4 * (
                ceiling + 1
            ) * (SCALE // 10**12)
            ok = good if ok is None else ok & good
        return np.flatnonzero(ok)

    def test(at, groups, ceiling):
        ans = []
        for dates in combinations(range(ticks), ticks - int(ticks == 4)):
            for idx in select(tuple(at[i] for i in dates), ceiling):

                def piece(z, idx=idx):
                    j = at[z]
                    return int(u[j, idx]), int(v[j, idx])

                rows = [
                    [piece(i) for i in dates if groups[i] == g] for g in set(groups)
                ]
                b = max(threshold(tuple(sorted(row)), ppm) for row in rows if row)
                ans.append((b, int(idx), dates))
        return min(ans) if ans else None

    fixed = tuple(range(1, ticks + 1))
    # One explicit survivor gives a ceiling for directed filtering.
    a, b = u[list(fixed)], v[list(fixed)]
    assert ppm % 100 == 0
    d = 10**4 * abs(a - b) - ppm // 100 * (a + b)
    probe = np.sort(d, axis=0)[-1 - int(ticks == 4)].argmin()
    ceiling = 10**12 * min(
        threshold(tuple((int(a[i, probe]), int(b[i, probe])) for i in g), ppm)
        for g in combinations(range(ticks), ticks - int(ticks == 4))
    )
    score, index, dates = test(fixed, [0] * ticks, int(ceiling) + 1)
    target = Q(1, ERROR_SCALE)
    pad = Q(2, SCALE)

    def pass_at(places):
        if places is None:
            return True
        assert abs(places[0] - target) > pad
        return places[0] > target

    passed = [[], []]
    count = 0
    for word, cells in panel:
        if len(set(word)) == 1:
            continue
        count += 1
        for j, g in enumerate(((0,) * ticks, word)):
            if pass_at(test(cells, g, 10**12 // ERROR_SCALE)):
                passed[j].append(word)
    assert abs(score - target) > pad
    return {
        "ticks": ticks,
        "observer": k,
        "ppm": ppm,
        "fixed": str(score),
        "gaps": list(dates),
        "witness": base[index].tolist(),
        "moves": count,
        "certified": [len(v) for v in passed],
        "first": [p[0] if p else None for p in passed],
    }


def run():
    return [one(m) for m in (15, 21)]


if __name__ == "__main__":
    emit(run())

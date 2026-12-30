"""Price the possible quotient multipliers of a common upper coordinate."""

from collections import Counter
from functools import cache
from itertools import combinations, combinations_with_replacement

import numpy as np

from ..fiftyfour.pivots import READINGS, layout, place
from ..fortyseven.common import past

AX = "adelruy"
GOALS = (5, 6, 7, 9, 11)


def simplex():
    I = np.eye(7, dtype=np.int64)
    U = I[None, :, :] * 6**6
    return layout(AX, 6 * I, np.arange(7)[None, :], np.array([6**7]), U.sum(axis=2), U)


def supply(flag):
    v = max(flag, key=len)
    old = sorted(w for w in flag if w != v)
    pool = ["", *AX, *old]
    high = Counter(
        "".join(sorted("".join(s)))
        for s in combinations_with_replacement(pool, 3)
        if sum(map(len, s)) > 15
    )
    free = sum(n - 1 for n in high.values())
    labels = sorted(
        "".join((Counter(w) - Counter(v)).elements())
        for w in high
        if Counter(w) >= Counter(v)
    )
    return free, labels, tuple(old)


def price():
    @cache
    def shape(spec):
        if not spec:
            return simplex()
        c, m = spec[-1]
        point = np.array([m.count(a) * (6 // c) for a in AX], dtype=np.int64)
        return place(shape(spec[:-1]), point)

    @cache
    def volume(old, omit, z):
        code = tuple((3, READINGS[g]) for g in GOALS if g not in omit)
        code += tuple((1, w) for w in old) + tuple((2, w) for w in z)
        return int(shape(code)[2].sum())

    data = past(55, "coflags")["cubic"]["degree15"]
    prev = past(57, "calibrations_flags")
    records = []
    for i, (u, v) in enumerate(data):
        if i in prev["old_omissions"] + [prev["flag"]]:
            continue
        assert u == v
        free, labels, old = supply(u)
        a = volume(old, (), ())
        assert a > 2**7 * 3**10
        V = []
        if max(map(len, old)) <= 7 and not free:
            for d in [1, 2]:
                for z in combinations(labels, d):
                    # Price two is necessary even when the actual
                    # multiplier involves only one formal variable.
                    lo = []
                    for omit in combinations(GOALS, d):
                        lo.append([omit, volume(old, omit, ()), volume(old, omit, z)])
                    V.append([z, lo])
        records.append([i, free, labels, a, V])
    n = volume.cache_info().currsize
    shape.cache_clear()
    volume.cache_clear()
    return records, n


def sign():
    # Coordinates are (a,e,r,n,d,u,y,F,G). Test every mixed monomial.
    # Specialization of the free charts to their intersection is onto.
    support = list(combinations_with_replacement("aernduyFG", 4))
    cells = [
        {w for w in support if set(w).isdisjoint(axes)} for axes in ("au", "ad", "adu")
    ]
    assert cells[0] & cells[1] == cells[2]
    choices = []
    for s in (-1, 1):
        for t in (-1, 1):
            if (s + 1) ** 2 == (t + 1) ** 2:
                choices.append([s, t])
    # inputs. Rank counts, including both pure axes and the mixed part.
    mixed = [len([w for w in s if {"e", "y"} <= set(w)]) for s in cells]
    return {"ranks": list(map(len, cells)), "mixed": mixed, "compatible": choices}


def run(times, inputs):
    result, n = price()
    assert len(result) == 37
    return {"cost": 2**7 * 3**10, "marks": result, "hulls": n, "chart": sign()}

"""Retain every chart selected before opening fresh signs."""

from collections import Counter
from random import Random

from ..fiftythree.support import unsigned
from ._angles import KEY, base, choices, edit, eligible, selected, sizes


def screen():
    rng = Random(54110)
    Z = Counter()
    for b in range(5000):
        F = list(range(16))
        rng.shuffle(F)
        t = eligible(F)
        n = 0
        if t:
            f = edit(F)
            for i, p, q, L, R in base(b % 2):
                same = sorted(map(f, L & R))
                Random(33300 + i).shuffle(same)
                if (
                    same[1].bit_count() == 4
                    and sum(z.bit_count() == 4 for z in same[1:]) >= 2
                    and not same[0] & t
                    and ((p ^ q) & t).bit_count() == 3
                ):
                    n += 1
        Z[n] += 1
    return sorted(Z.items())


def run(times, inputs):
    result = []
    for group in ("controls", "exchange", "ordered"):
        L = []
        for j in selected(group):
            D = sizes(j)
            if j in (0, 1, 18, 20, 21, 111, 200, 241):
                assert D == Counter(unsigned(j))
            L.append(
                [
                    j,
                    D.total(),
                    sum(v for (k, z), v in D.items() if k == KEY),
                    D[KEY, 3],
                    D[KEY, 2],
                ]
            )
        result.append([group, L])
    return {"screen": screen(), "selected": choices(), "groups": result}

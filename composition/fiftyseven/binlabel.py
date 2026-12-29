"""Optimal choice among the shortest single-bin repairs, with two levels of marking."""

from collections import defaultdict
from functools import cache
from itertools import combinations
from math import gcd

import numpy as np

from ..fiftysix._oriented import rotate
from ..fortyseven.common import get
from .contact import board
from .startlabels import marking

REQUIRES = ("startlabels",)


@cache
def buy(n, conflicts):
    out = []
    for k in (1, 2):
        r = marking(n, conflicts, k)
        out.append(None if r is None else r[:3])
    return out


def resolve(n, masks, hist, marks, stream):
    data = defaultdict(dict)
    for x, h, m, s in zip(masks, hist, marks, stream, strict=True):
        data[h, s][m] = ((m & s).bit_count(), x)
    conflicts = set()
    for words in data.values():
        for (u, (a, x)), (v, (b, y)) in combinations(words.items(), 2):
            if a != b:
                conflicts.add(int(u ^ v))
    return buy(n, tuple(sorted(conflicts)))


def without_dates(n, masks, hist, marks, stream):
    data = defaultdict(dict)
    for i, (h, m, s) in enumerate(zip(hist, marks, stream, strict=True)):
        overlap = (s & m).bit_count()
        k = (h, s.bit_count(), m)
        if data[k] and overlap not in data[k]:
            a, j = next(iter(data[k].items()))
            return [
                int(masks[i]),
                int(masks[j]),
                int(m),
                int(stream[i]),
                int(stream[j]),
                overlap,
                a,
            ]
        data[k][overlap] = i
    return None


def slots(m, old, choices):
    masks, _A, L = board(m)
    n = 2 * m
    ids = {int(x): j for j, x in enumerate(masks)}
    ix = np.array([[ids[rotate(x, n, k)] for k in range(n)] for x in ids])
    a, b = np.minimum(L[:, [old[0] - 1, old[1] - 1]], 15).T

    def classified(x):
        return np.unique(np.sort(x[ix], axis=1), axis=0, return_inverse=True)[1].ravel()

    H = classified(a * 32 + b)
    bit = 1 << np.arange(n)
    out = []
    for t, trial in enumerate(choices):
        if trial is None:
            out.append(None)
            continue
        price = trial["options"][0][0]
        code = (a * 32 + b, a, b)[t]
        J = classified(code)
        rows = []
        for cost, u, opts in trial["options"]:
            if cost != price:
                break
            arrival = np.minimum(L[:, u - 1], cost)
            for x, z, w in opts:
                if z == cost:
                    continue
                q = code == x
                p = arrival == z
                marks = q[ix] @ bit
                stream = p[ix] @ bit
                assert cost == u + 4 and set(np.unique(arrival)) == {z, cost}
                assert gcd(w, 21 if m == 7 else 8) == 1
                rich = resolve(n, masks, H, marks, stream)
                plain = resolve(n, masks, J, marks, stream)
                fail = without_dates(n, masks, H, marks, stream)
                rows.append([u, x, z, w, rich, plain, fail])
        out.append({"price": price, "prices": rows})
    return out


def run(times, inputs):
    S = get("startlabels", inputs)
    return {
        str(2 * m): slots(m, old, S[key]["choices"])
        for m, key, old in ((7, "fifteen", (2, 8)), (8, "earlier", (1, 2)))
    }

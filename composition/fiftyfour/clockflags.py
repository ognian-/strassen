"""Minimum disclosure to attain the fully informed worst-case radius."""

from functools import cache
from itertools import pairwise

from ..fortyseven.common import get
from ._clockopt import BASE, event, groups, pair, price, report, strict_left

S = tuple(groups())
A = S.index((8, 9))
B = S.index((8, 12))
C = S.index((9, 12))


def candidate_ends(E, limit):
    # List the first cap of each new best left fraction in range.
    upper = strict_left(E, limit)[0]
    n = int(BASE.denominator)
    out = [n]
    current = BASE
    while current < upper:
        l, r = n, limit
        while r > l + 1:
            t = (r + l) // 2
            if strict_left(E, t)[0] > current:
                r = t
            else:
                l = t
        n = r
        current = strict_left(E, n)[0]
        assert current.denominator == n
        out.append(n)
    return out


@cache
def value(q, w):
    return tuple(report(price(w, q), 32))


def choices(n):
    qs = [strict_left(pair(g)[0], n)[0] for g in S]
    actions = sorted(set(qs))
    costs = {
        (i, x): value(x, pair(g)[1])
        for x in actions
        for i, g in enumerate(S)
        if x <= qs[i]
    }
    scores = sorted(set(costs.values()))
    assert all(l[1] < r[0] for l, r in pairwise(scores))
    informed = min(costs[i, q] for i, q in enumerate(qs))
    lowest = [i for i in range(len(S)) if costs[i, qs[i]] == informed]
    mask = [
        sum(
            1 << j
            for j, x in enumerate(actions)
            if costs.get((i, x), (-1,)) >= informed
        )
        for i in range(len(S))
    ]
    assert all(m and m + (m & -m) == 1 << m.bit_length() for m in mask)
    # Minimum meeting set and a disjoint lower certificate.
    seen = 0
    pack = []
    for i, m in sorted(enumerate(mask), key=lambda h: h[1].bit_length()):
        if seen & m == 0:
            pack.append(i)
            seen |= 1 << (m.bit_length() - 1)
    assert all(mask[i] & seen for i in range(len(S)))
    assert sum(mask[i].bit_count() for i in pack) == sum(
        int(x) for x in bin(sum(mask[i] for i in pack))[2:]
    )

    def meet(indices):
        r = (1 << len(actions)) - 1
        for i in indices:
            r &= mask[i]
        return r

    flags = []
    for j in (8, 9, 10, 12):
        if meet(i for i, v in enumerate(S) if j in v) and meet(
            i for i, v in enumerate(S) if j not in v
        ):
            flags.append(j)
    blind = min(costs[i, actions[0]] for i in range(len(S)))
    assert blind == costs[B, qs[A]]
    assert (blind == informed) == (len(pack) == 1)
    return {
        "start": n,
        "quotes": list(map(str, actions)),
        "value": informed,
        "blind": blind,
        "critical": lowest,
        "menu": seen,
        "pack": pack,
        "allowed": mask,
        "flags": flags,
    }


def permanent():
    # The upper ceiling on any price disclosed as (8,9) is strict.
    h = event(*pair(S[A]))[1]

    def wins(n):
        q = strict_left(pair(S[C])[0], n)[0]
        l, r = price(pair(S[B])[1], q)
        v = report((l, r))
        assert v[1] < h[0] or v[0] > h[1]
        return v[0] > h[1]

    low, high = 4979, 10**7
    assert not wins(low) and wins(high)
    while high - low > 1:
        t = (high + low) // 2
        if wins(t):
            high = t
        else:
            low = t
    return high


def run(times, inputs):
    z = get("clockcaps", inputs)
    assert [a[0] for a in z["pairs"]] == list(map(list, S))
    limit = permanent()
    starts = sorted({n for g in S for n in candidate_ends(pair(g)[0], limit)})
    rows = [choices(x) for x in starts]
    assert starts[-1] == limit and rows[-1]["flags"] == [12]
    return {"threshold": limit, "groups": list(map(list, S)), "classes": rows}

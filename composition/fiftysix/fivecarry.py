"""Private service can forbid a substitution at every price and length."""

from collections import Counter

from ..fiftyfour._borrow import Routes
from ..fiftyfour._dates import read
from ..fiftythree.owners import sources
from ..fortyseven.common import past
from .carrypair import PERMITS, qualify
from .gateproof import bits, names


def frozen(B):
    # If 71 changes, its original has to move to the other changed
    # position. Enumerate that slot, and only the other new physical name.
    P = B.P
    freeze = []
    for h in range(83):
        if h == 71:
            continue
        count = Counter()
        options = B.supply(B.own[h]) + [-1]
        for m in options:
            v = P[h] if m < 0 else B.unused[m][0]
            Q = P[:]
            Q[71], Q[h] = v, P[71]
            q = read(Q, B.H, B.initial)
            if q:
                p, f, _ = q
                assert not f
                count[p] += 1 if m < 0 else len(B.unused[m])
        if count:
            freeze.append([h, sorted(count.items())])
    return freeze


def check(B, g):
    qualify(B, g)
    C = set(B.H.values())
    P = B.P
    empty = {h for h, r in enumerate(B.own) if not r}
    assert empty == {60, 65}
    assert B.own[81] == bits(130) and B.own[82] == bits(187)
    for h in PERMITS:
        assert B.own[h] & bits(max(names(B.H[P[h]])))
    special = bits(73, 119, 189, 149, 164)
    assert not any(m & special and any(m & B.H[P[h]] for h in PERMITS) for m in C)
    if g:
        # None of the early exclusive sets can be covered by the two
        # supplements and a request that must also retain a tail owner.
        for h in range(71):
            if h in empty:
                continue
            for m in C:
                if m & bits(130, 187):
                    assert B.own[h] & ~(m | bits(119, 189, 40, 43, 177, 124))
        for t in (40, 43):
            assert not B.initial & bits(t)
        assert not any(m & bits(70) and m & bits(40, 43, 73, 119, 189) for m in C)
    else:
        for h in (12, 71):
            assert all(B.own[h] & ~m for m in B.unused)
        alternatives = {m for m in C if m & bits(149, 164) and m != B.H[P[12]]}
        for t in range(83):
            if t not in empty | {12}:
                assert not any(m & B.own[t] for m in alternatives)
    return sorted(empty)


def study(B, g):
    check(B, g)
    positions = Counter()
    distances = Counter()
    swaps = past(54, "swaptime")[g]["swaps"]
    for i, j, _, q, _, _ in swaps:
        if len(q) == 5:
            positions[i, j] += 1
        if g and 71 in (i, j):
            distances[len(q)] += 1
    labels = past(55, "longdates")[g]["codes"]
    rest = labels[sum(len(q) > 4 for _, _, _, q, _, _ in swaps) :]
    lost_floor = 0
    for (i, j, u, v, m, p, f, d, _), token in zip(
        past(55, "peakdates")[g]["long"], rest, strict=True
    ):
        if d == 5:
            positions[i, j] += m
        if g and 71 in (i, j):
            assert not f
            distances[d] += m
            if d == 5:
                assert p == 96
                if ord(token) == p - 95 + 65:
                    lost_floor += m
    key = Counter()
    for (i, j), m in positions.items():
        assert not ({i, j} <= {60, 65, 81, 82} and {i, j} & {60, 65})
        if {i, j} & {11, 12, 71}:
            assert (i == 11 and j in [60, 65]) or (g and i in [60, 65] and j == 71)
            key[i, j] += m
    old = past(55, "longdates")[g]["fees"]
    n = sum(v for (k, d, t, w), v in old if d == 5)
    assert n == sum(positions.values())
    blocked = frozen(B) if g else []
    assert sum(v for _, rows in blocked for _, v in rows) == sum(distances.values())
    return {
        "five": n,
        "preserved": n - distances[5],
        "floor": sum(v for (_, d, p, c), v in old if d == 5 and p == c),
        "lost_floor": lost_floor,
        "special": sorted(key.items()),
        "frozen": blocked,
        "distances": sorted(distances.items()),
    }


def run(times, inputs):
    P, L = sources()
    return [study(Routes(P, F), g) for g, F in enumerate(L)]

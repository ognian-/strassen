"""One owner packing forbids a transfer along a genuine graph bridge."""

from collections import Counter

from ..fiftyfour._borrow import Routes
from ..fiftyfour._dates import read
from ..fiftythree.owners import sources
from ..fortyseven.common import past
from ._carried import replay
from .gateproof import bits
from .lastowners import component_dates
from .transfercuts import Obstacles

MARKED = [
    0,
    22,
    26,
    27,
    32,
    42,
    45,
    73,
    78,
    80,
    84,
    87,
    89,
    90,
    106,
    112,
    116,
    119,
    125,
    132,
    140,
    141,
    142,
    143,
    146,
    147,
    149,
    155,
    157,
    162,
    164,
    166,
    170,
    172,
    184,
    188,
    189,
    190,
    191,
    193,
    194,
    201,
    211,
    214,
]
INDEPENDENT = [
    83,
    84,
    85,
    86,
    87,
    88,
    89,
    90,
    91,
    92,
    94,
    95,
    96,
    97,
    98,
    99,
    100,
    101,
    102,
    103,
    104,
    105,
    106,
    107,
    108,
    110,
    111,
    112,
    113,
    114,
    115,
    116,
    118,
    119,
    120,
    122,
    123,
    124,
    125,
    126,
    128,
    129,
    130,
    132,
    133,
    134,
    135,
    136,
    137,
    138,
    139,
    140,
    141,
    142,
    143,
    145,
    146,
    147,
    148,
    149,
    150,
    151,
    152,
    153,
    154,
    155,
    156,
    158,
    159,
    160,
    161,
    162,
    166,
    184,
    185,
    187,
    190,
    196,
    200,
    202,
    207,
    217,
    220,
]


def verify(B):
    X, I = bits(*MARKED), bits(*INDEPENDENT)
    assert X.bit_count() == 44 and I.bit_count() == 83
    assert (X | I) & ~B.initial == 0
    gate = bits(22, 208)
    assert gate & I == 0 and gate & X == bits(22)
    allowed = {m for m in set(B.H.values()) if not m & ~B.initial}
    assert {m for m in allowed if m & X and m & ~X} == {gate}
    assert all((m & I).bit_count() <= 1 for m in allowed if not m & bits(22))
    assert B.own[80] == bits(112, 214)
    assert B.H[B.P[80]] & ~X == 0
    assert not any(B.H[p] & X for p in B.P[81:])
    assert [v for v, m in B.H.items() if not B.own[80] & ~m] == [B.P[80]]
    return X


def census(B):
    X = verify(B)
    P = B.P
    _groups, last = component_dates(set(B.H.values()), [B.H[v] for v in P])
    count = Counter()
    for i in range(80):
        for m in [-1, *B.supply(B.own[i])]:
            target = P[i] if m < 0 else B.unused[m][0]
            Q = P[:]
            Q[i], Q[80] = P[80], target
            x = read(Q, B.H, B.initial)
            if not x or x[0] != 95:
                continue
            u = B.H[target]
            assert u != bits(22, 208)
            if u & X:
                continue
            count[int(m < 0), int(last[u] < 80)] += 1 if m < 0 else len(B.unused[m])
    return sorted(count.items())


def study(B, g):
    counts = census(B)
    P = B.P

    def fresh(h, x):
        return [h, B.unused[bits(x)][0]]

    path = [
        fresh(60, 146),
        fresh(78, 174),
        fresh(59, 133),
        [78, P[59]],
        [59, P[78]],
        [60, P[60]],
    ]
    c, trace = replay(B, path, True)
    assert c == 96
    d = next(
        len(p)
        for i, j, _, p, _, _ in past(54, "swaptime")[g]["swaps"]
        if (i, j) == (59, 78)
    )
    assert d == len(trace)
    w, cert = Obstacles(B, False).estimate(59, 78, B.H[P[59]])
    assert w == 101
    return {"impossible": counts, "path": trace, "charged": [w, cert]}


def run(times, inputs):
    P, L = sources()
    return [study(Routes(P, F), g) for g, F in enumerate(L)]

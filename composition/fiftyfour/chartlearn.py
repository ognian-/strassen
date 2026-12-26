"""Minimum cumulative survivals of legal probes, before the next keys are drawn."""

from collections import Counter

from ..fiftythree._frames import FRAMES, MENU, basis, physical
from ..fiftythree._priority import execute
from ..fiftythree.pencils import controls, solve, units
from ..fortyseven.common import get
from .chartmasks import power_mask
from .common import old


def mix(X):
    a, b, c, d = X
    a ^= b
    b ^= c
    c ^= d
    d ^= a
    a ^= c
    return (a, b, c, d)


def normalized(X):
    U = [0] * 4
    for x in X:
        while x & 15:
            j = ((x & 15) & -(x & 15)).bit_length() - 1
            if not U[j]:
                U[j] = x
                break
            x ^= U[j]
    assert all(U)
    for j in range(3, -1, -1):
        for i in range(j):
            if (U[i] >> j) & 1:
                U[i] ^= U[j]
    assert [t & 15 for t in U] == [1, 2, 4, 8]
    return U


def signature(X):
    U = normalized(X)
    return power_mask(
        [
            sum(((x >> (4 * i)) & 15) << (4 * j) for j, x in enumerate(U))
            for i in range(1, 4)
        ]
    )


def table(X):
    rows = execute("pencils", "".join(" ".join(map(str, x)) + "\n" for x in X))[16:]
    assert len(rows) == 32768
    return [v for _, v, _ in rows]


def survival(masks):
    return [sum((z & k) == k for z in masks) for k in range(128)]


def price(N, order):
    costs = []
    h = 0
    for a in order:
        costs.append(N[h])
        h |= 1 << (a - 1)
    return [sum(costs), list(order), costs, N[h]]


def opt(N, menus):
    dist = [(0, ())]
    for m in range(1, len(N)):

        def before(i, m=m):
            j = m ^ (1 << (i - 1))
            cost, s = dist[j]
            return cost + N[j], s + (i,)

        dist.append(min(before(i) for i in units(m)))
    best = min(dist[m] for m in menus)
    candidates = sum(dist[m][0] == best[0] for m in menus)
    control = min(tuple(units(v)) for v in menus)
    return {
        "best": price(N, best[1]),
        "winners": candidates,
        "natural": price(N, control),
    }


def families():
    d = old("pencils")["globalTest"]
    return {"grid": d["minCases"], "ten": d["unresolvedByNine"]}


def target_masks():
    return [127 ^ (1 << i) for i in range(7)]


def fastsummary(N):
    return opt(N, target_masks())


def measure(G):
    out = {}
    for l, P in families().items():
        out[l] = opt(G, P)
    return out


def run(times, inputs):
    # The same 84 shear types in a basis unknown to the test.
    X = [mix(physical((2 * i + 1) * FRAMES)) for i in range(len(MENU))]
    neg = [signature(x) for x in X]
    assert 127 not in neg and all(
        signature(mix(physical(2 * i * FRAMES))) == 127 for i in range(len(MENU))
    )
    first = controls()[1]
    universal = []
    for l, P in families().items():
        z = Counter()
        for p in P:
            # One known invertible combination leaves at most one quotient
            # direction uncovered by a universal panel.
            z[len({v >> 1 for v in units(p) if v >> 1})] += 1
            assert solve(first, p)[0] == 0x8421
        assert min(z) >= 6
        universal.append([l, sorted(z.items())])
    A = table(X)
    B = survival(neg)
    whole = get("chartmasks", inputs)["allPass"]
    full = fastsummary(whole)
    least = [
        min(q for m, q in enumerate(whole) if m.bit_count() == k) for k in range(8)
    ]
    assert full["best"][2] == least[:6]
    return {
        "general": measure(A),
        "known": fastsummary(B),
        "normalizedMasks": neg,
        "cover": universal,
        "all": full,
        "fullRows": sum(len(basis(x)) == 16 for x in X),
    }

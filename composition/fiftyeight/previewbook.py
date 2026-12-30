"""Price of refining a joint report to deliver its first answer immediately."""

from collections import Counter
from itertools import combinations

from ..fiftyfive.turnboard import bits, certificates
from ..fiftyseven import aheadjoint


def colouring(H, vertices):
    """Meet a clique with a partition. Neither search is trusted without both."""
    V = sorted(vertices)
    V.sort(key=lambda i: -sum(H[i] >> j & 1 for j in V))
    clique = []

    def visit(path, live):
        nonlocal clique
        if len(path) > len(clique):
            clique = path
        for i, v in enumerate(live):
            if len(path) + len(live) - i <= len(clique):
                break
            visit([*path, v], [j for j in live[i + 1 :] if H[v] >> j & 1])

    visit([], V)
    colours = [1 << i for i in clique]

    def fill(items):
        if not items:
            return True
        x = min(items, key=lambda y: sum(not h & H[y] for h in colours))
        for i, h in enumerate(colours):
            if not h & H[x]:
                colours[i] |= 1 << x
                if fill([t for t in items if t != x]):
                    return True
                colours[i] ^= 1 << x
        return False

    assert fill([x for x in V if x not in clique])
    assert all(H[x] >> y & 1 for x, y in combinations(clique, 2))
    assert all(all(not H[x] & c for x in bits(c)) for c in colours)
    return clique, [list(bits(c)) for c in colours]


def isolated(H, d):
    """Triangle-free support beside a nonempty independent set of isolates.

    The no-isolate bound 11 is the independent LVII triangle-free census.
    For weight c>=1 of prescribed isolates, exclude weight 2(5-c)+2.
    """
    S = sum(1 << j for j, v in enumerate(d) if v)
    total = Counter()

    def tri(live, group, limit):
        assert limit >= 0
        if live.bit_count() <= limit // 5:
            return
        if sum(d[i] for i in bits(live)) <= limit:
            return
        for i in bits(live):
            live ^= 1 << i
            use = live
            for j in bits(H[i] & group):
                use &= ~(H[i] & H[j])
            tri(use, group | 1 << i, limit - d[i])

    def extend(free, rest, c):
        if c:
            total[c] += 1
            tri(rest, 0, 2 * (5 - c) + 1)
        for i in bits(free):
            free ^= 1 << i
            neighbours = ~(H[i] | (1 << i))
            assert c + d[i] <= 5
            extend(free & neighbours, rest & neighbours, c + d[i])

    extend(S, S, 0)
    return dict(sorted(total.items()))


def weighted(mass):
    return min(3, max(mass - 1, 0))


def run(times, inputs):
    J, G, U, _ = aheadjoint.book()
    groups, _ = aheadjoint.audit(J, G, U)
    assert len(groups) == 1430 and sum(map(len, groups)) == 8464
    d = certificates()["dual"]
    H = [sum(1 << j for j, y in enumerate(J) if G[x] >> y & 1) for x in J]
    assert sum(d) == 189
    proof = isolated(H, d)
    assert all(
        weighted(i) + weighted(j) <= weighted(i + j)
        for i in range(6)
        for j in range(6 - i)
    )
    reports = []
    for side in [0, 1]:
        prices = []
        witness = []
        for i, V in enumerate(groups):
            vertices = {x[side] for x in V}
            clique, partition = colouring(H, vertices)
            prices.append(len(clique))
            if len(clique) > 1:
                witness.append([i, clique, partition])
        hist = dict(sorted(Counter(prices).items()))
        taps = [0]
        for k in sorted(prices, reverse=True):
            if k > 1:
                taps.append(taps[-1] + k - 1)
        reports.append(
            {
                "histogram": hist,
                "total": sum(prices),
                "costs": [sum(prices) - x for x in taps],
                "partial": witness,
            }
        )
    assert [z["total"] for z in reports] == [1667, 1668]
    return {
        "isolates": proof,
        "joint": 1430,
        "immediate": 1437,
        "lower_for_fixed_joint": [
            [j, max(1437, (4 * 2 * 189 * 38 - 29 * j + 10) // 11)]
            for j in range(1429, 1438)
        ],
        "refinements": reports,
    }

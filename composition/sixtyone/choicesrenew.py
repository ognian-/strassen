"""Price an actual new outsider at either four-date boundary."""

from fractions import Fraction as Q

from ..sixty.choicesbase import emit
from ..sixty.choiceswalsh import G, hull, old, past, roots


def known(j, z, k, unit, mode, truth, costs, extra):
    S = (1 << j) | (1 << k)
    q = tuple(x if (S >> i & 1) else 0 for i, x in enumerate(z))
    active = roots(S, q, mode != "verified")
    t = max(truth[unit, *x] for x in active)
    l = max(costs[unit][x] for x in active)
    if mode == "end" and not unit:
        v = sum(1 << i for i in [j, k] if z[i] == 1)
        if v:
            m = sum(1 << i for i in [j, k] if z[i] < 2)
            for g in G:
                X = [
                    a for a in G if not (a ^ g) & ~m and ((a ^ g) & v).bit_count() <= 1
                ]
                U = [a for a in X if not (a ^ g) & v]
                if X != U:
                    x = sum(1 << a for a in X)
                    u = sum(1 << a for a in U)
                    h, r = extra[x, u, v]
                    t, l = max(h, t), max(r, l)
    return t, l


def price(table, when):
    # Table rows include the lower cost to each fixed outsider.
    n = tuple(sorted({sum(z) for z, v in table}))
    cells = (
        [[0, 1, 2]]
        if when == 0
        else [[0], [1, 2]]
        if when == 1
        else [[i] for i in range(3)]
    )
    knownlists = []
    for cell in cells:
        choices = []
        for r in n:
            val, z = min((max(v[i] for i in cell), z) for z, v in table if sum(z) == r)
            choices.append([r, val, z])
        knownlists.append(hull(choices, 4))
    return knownlists


def service(n, mode):
    if mode == "verified":
        return [(0, 10 * n - 1), (1, 8 * n - 1), (4, 4 * n + 1)]
    return [
        (0, 10 * n - 1),
        (1, 8 * n + 1),
        (2, 8 * n - 1),
        (3, 8 * n - 3),
        (4, 6 * n + 2),
        (5, 6 * n - 1),
        (8, 4 * n + 1),
    ]


def compare(large, small):
    pts = {Q(0)}
    for rows in [large, small]:
        for i, j, *_ in rows:
            for a, b, *_ in rows:
                if i < a and j > b:
                    pts.add(Q(j - b, 4 * (a - i)))
    paid = []
    for x in sorted(pts):
        d, e = [min(4 * x * i + j for i, j, *_ in tab) for tab in (large, small)]
        assert d >= e
        paid.append([str(y) for y in (x, d, e, d - e)])
    m = max(Q(r[-1]) for r in paid)
    return [str(m), [r[0] for r in paid if Q(r[-1]) == m]]


def run():
    D = past(60, "choiceswalsh")
    _P, truth, costs = old()
    extra = {(x, u, s): (t, l) for x, u, s, t, l in D["roots"]}
    rows = []
    for unit, mode, j, bars, values in D["lower"]:
        L = [[], []]
        witness = []
        slopes = set()
        for z, (first, allgood, T, R, B, C, U), b, slope in values:
            if (
                sum(z) >= (8 if mode != "verified" else 4)
                and tuple(z) != (2 if mode != "verified" else 1,) * 4
            ):
                continue
            ends = [
                known(j, z, j ^ i, unit, mode, truth, costs, extra) for i in range(1, 4)
            ]
            L[0].append((z, [first + T + t + l for t, l in ends]))
            L[1].append((z, [first + B + l for t, l in ends]))
            witness.append([z, first, T, B, ends])
            if not unit and mode != "end":
                t, r = max(ends)
                assert all(a <= t and y <= r for a, y in ends)
                slopes.add((sum(z), first + T + r, slope[1], t))
        cheap = sorted(
            q
            for q in slopes
            if not any(
                r != q and all(i <= h for i, h in zip(r, q, strict=True))
                for r in slopes
            )
        )
        results = []
        for i in range(2):
            contracts = [price(L[i], w) for w in range(3)]
            knownone = contracts[0][0]
            dif = compare(bars[3 if i else 4], knownone)
            advance = None
            if mode != "end" and not unit:
                early = contracts[2][0]
                for line in contracts[2]:
                    compare(early, line)
                advance = compare(knownone, early)
            probes = []
            if not i and not unit and mode != "end":
                q = Q(4) if mode == "verified" else Q(5, 2)
                for cell in ((0, 1), (0, 2), (1, 2), (0, 1, 2)):
                    value, z = min(
                        (max(w[k] for k in cell) + q * sum(z), z) for z, w in L[i]
                    )
                    probes.append([cell, str(value), z])
            results.append([knownone, dif, advance, contracts[1:], probes])
        rows.append([unit, mode, j, witness, cheap, results])
    profiles = []
    for n in range(3, 14):
        profiles.append([n, hull([(x, y, []) for x, y in service(n, "exposed")], n)])
    return {"prices": rows, "candidate": profiles}


if __name__ == "__main__":
    emit(run)

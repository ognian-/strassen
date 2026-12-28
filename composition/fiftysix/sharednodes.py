"""One physical tree per signal, with up to two shareable nodes installed."""

from itertools import combinations, permutations, product

from ..chiral_pilot import bracket
from ..fiftyfive._thirdmark import engine
from ..fiftyfive.triplegate import features, score
from ..fiftyfour._trinity import Triple
from ..fiftythree._serial import graph

PAIRS = (3, 5, 6)
GROUPS = tuple(
    tuple(
        tuple(j for j in range(3) if PAIRS[j] & mark == key)
        for key in dict.fromkeys(p & mark for p in PAIRS)
    )
    for mark in (0, 2, 1, 3)
)


def plans(request, T, use, h, pad, unit=1):
    gross = []
    plans = []
    for i, trace in enumerate(T):
        v, F = features(request, trace)
        G = unit * v[0] + sum(
            a * b for a, b in zip(v[1:], (*use, h, *pad), strict=True)
        )
        gross.append(G)
        slots = {}
        for index, (j, depth, members) in enumerate(trace[3]):
            bad = sum(
                1 << j0
                for j0 in range(3)
                if members >> j0 & 1 and request[j0][depth] != j
            )
            if bad.bit_count() >= 2:
                slots[index] = bad
        assert set(F) == set(slots.values())
        for s in range(min(2, len(slots)) + 1):
            for subset in combinations(slots, s):
                supports = [sum(slots[node] & p == p for node in subset) for p in PAIRS]
                bill = tuple(G - h * int(bool(z)) for z in supports)
                multi = tuple(G - h * z for z in supports)
                plans.append((i, subset, bill, multi))
    return gross, plans


def menu(plans, mode=2, max_size=2, partitions=GROUPS):
    out = []
    for groups in partitions:
        blocks = []
        for block in groups:
            possible = [
                (max(v[mode][j] for j in block), i)
                for i, v in enumerate(plans)
                if len(v[1]) <= max_size
            ]
            best = min(possible)[0]
            blocks.append([block, best, [i for cost, i in possible if cost == best]])
        out.append([max(b[1] for b in blocks), blocks])
    return out


def portfolios(plans, mode=2):
    # At most one installed set per distinct delivered tree.
    entries = []
    for k in (1, 2, 3):
        best = None
        for picks in combinations(range(len(plans)), k):
            if len({plans[i][0] for i in picks}) != k:
                continue
            val = tuple(min(plans[i][mode][j] for i in picks) for j in range(3))
            cost = max(val)
            trial = (cost, sum(val), val, picks)
            if best is None or trial < best:
                best = trial
        if best is not None:
            entries.append(best)
    return entries


def case(get, x, words, use, h, pad, unit=1):
    w = tuple(tuple(map(int, a)) for a in words.split("/"))
    T = get(x, len(w[0]), len(w[1]))
    G, J = plans(w, T, use, h, pad, unit)
    M = menu(J)
    price = [q[0] for q in M]
    H, R, L, S = price
    if unit == 1:
        checks = score(w, T, use, h, pad)[-1]
        assert [q[0] for q in checks[:4]] == [min(G), *[b[1] for b in M[-1][1]]]
    return {
        "x": x,
        "request": words,
        "fees": [use, h, pad, unit],
        "traces": [[w, z, c, F] for w, z, c, F, t in T],
        "gross": G,
        "sets": J,
        "one": [v[0] for v in menu(J, max_size=1)],
        "selector": [
            [[a[1], b[1]] for a, b in zip(s[1], t[1], strict=True)]
            for s, t in zip(menu(J, max_size=1), M, strict=True)
        ],
        "C alone": menu(J, partitions=(((0,), (1, 2)),))[0][0],
        "two": M,
        "all_uses": [v[0] for v in menu(J, mode=3)],
        "prices": price,
        "interaction": R + L - H - S,
        "portfolios": portfolios(J),
    }


def reverse():
    # Shared flags, fourfold units.
    job = Triple((65, 42, 48), 3, 4, True)
    result = []
    assert len(graph(2, True)[0]) == 272
    for reset in (False, True):
        bill, paths = job.solve((2, 1, 1), reset, True)
        rows = []
        for i, T in enumerate(paths):
            for cost, Q, Y in T:
                x, y = Y[-1]
                b = bracket((x, 0, y), (0, 1, 0))[1]
                assert b == x - y and (x + y + b, x + y - b) == (2 * x, 2 * y)
                rows.append([i, cost, Q, Y, b, x + y])
        h, r, l, s = bill
        result.append([reset, bill, r + l - h - s, rows])
    rows = result[0][-1]
    fits = {}
    for i, c, Q, Y, b, t in rows:
        if i:
            continue
        x, y = Y[-1]
        fits[Q[-1]] = fits.get(Q[-1], False) or x <= 457 and y <= 451
    assert fits == {(283, 283): True, (286, 280): False}
    return result


def run(times, inputs):
    S, get = engine()
    start = ((0, 7), (0, 8), (0, 8)), ((8, 7), (8,), (8,)), ((0, 8, 7), (0, 8), (0, 8))
    legal = []
    for a, b, c in start:
        choices = []
        for x in S:
            T = get(x, len(a), len(b))
            if T:
                choices.append([x, len(T)])
        legal.append(choices)
    rows = []
    zero = (0, 0, 0)
    for x, triple in product((70, 71), permutations("126")):
        i, j, k = triple
        for h in (47, 48):
            v = case(get, x, f"{i}87/{j}8/{k}8", zero, h, zero)
            rows.append(v)
            assert v["interaction"] == int(h == 48)
    rows.append(case(get, 66, "107/60/01", zero, 23, zero, 2))
    rows.append(case(get, 66, "107/60/01", zero, 12, zero))
    rows.append(case(get, 128, "87/08/78", (92, 0, 46), 1, (1, 0, 0)))
    rows.append(case(get, 257, "187/28/68", zero, 48, zero))
    rows.append(case(get, 257, "107/60/01", zero, 12, zero))
    return {"legal": legal, "groups": GROUPS, "walks": rows, "games": reverse()}

"""Delayed orientation information and address-independent Y maps."""

import json
from collections import Counter
from itertools import product
from time import perf_counter
from .common import get
from ..twentyfive import recovery as old
from ..twentyfive.recovery import words, canonical, prices, zero, H

FULL = words((6, 6))
YES = 0b110011
NO = 0b001100


def bitset(v):
    return sum(1 << j for j in v)


def addresses(charts):
    # Use the same coordinates on the actual letters irrespective of the
    # input address. In particular (3,1) in the last tile has index five.
    charts = [q[3] for q in charts]
    order = []
    for axis in range(3):
        lookup = {}
        for group in charts[5][axis]:
            for i, point in enumerate(group):
                lookup[tuple(point)] = i
        assert len(lookup) == 36
        order.append(lookup)
    out = {}
    for mask in range(1, 64):
        counts = Counter()
        for address in product(*(range(len(r)) for r in charts[0])):
            labels = {}
            for i in old.choices(mask):
                groups = charts[i]
                for q in product(*(groups[h][j] for h, j in enumerate(address))):
                    v = tuple(order[h][tuple(x)] for h, x in enumerate(q))
                    index = FULL.index(v)
                    assert labels.setdefault(index, q) == q
            counts[bitset(labels)] += 1
            if address == (0, 0, 0):
                assert len(labels) == len(words(canonical(mask)))
        out[mask] = [[m, n] for m, n in sorted(counts.items())]
    return out


def inherited(p, shape, b):
    v = next(r for r in p["blocks"] if tuple(r["shape"]) == shape)
    program = v["separate"][b][2]
    colours = {}
    for wire, a, d, j in program["ops"]:
        assert a == d == 0
        for r in program["programs"][j][0]:
            colours[tuple(v["words"][r])] = [wire]
    return colours


def menu(p, b, s):
    def left(x):
        return x < 2

    def fine(x):
        return x % 2

    def domain(a, d):
        return [i for i, (x, y, z) in enumerate(FULL) if z < (a if left(x) else d)]

    def end(half):
        return [
            i
            for i, (x, y, z) in enumerate(FULL)
            if z == 5 and (half is None or x // 2 == half)
        ]

    if (b, s) == (0, 30):
        shapes = [domain(5, 0), domain(0, 5), end(0), end(1)]
        return [[15 * fine(x) + 5 * y + z % 5] for x, y, z in FULL], shapes
    if (b, s) in [(0, 36), (1, 4)]:
        c = inherited(p, (6, 0), b)
        return [c[fine(x), y, z] for x, y, z in FULL], [domain(6, 0), domain(0, 6)]
    if (b, s) == (0, 60):
        # The extra last point reuses a state in the opposite half.
        c = inherited(p, (5, 5), b)
        return [c[(x + 2) % 4, y, 0] if z == 5 else c[x, y, z] for x, y, z in FULL], [
            domain(5, 5),
            domain(6, 0),
            domain(0, 6),
            end(None),
        ]
    if (b, s) in [(0, 66), (1, 6)]:
        c = inherited(p, (6, 5), b)
        for x, y in product([2, 3], range(3)):
            # One extra coefficient at b=0 separates the two last points
            # even if both occur at the residual singleton address.
            c[x, y, 5] = c[x - 2, y, 5] + (c[x - 2, y, 0] if b == 0 else [])
        return [c[q] for q in FULL], [domain(6, 5), domain(5, 6), end(None)]
    c = inherited(p, (6, 6), b)
    return [c[q] for q in FULL], [domain(6, 6)]


def compile_all(p):
    v, m, c = old.data((6, 6))
    assert v == FULL
    out = []
    for b, amounts in enumerate([[30, 36, 60, 66, 72], [4, 6, 7], [2], [1]]):
        rows = [i for i, w in enumerate(c[zero]) if w <= b]
        for s in amounts:
            y, domains = menu(p, b, s)
            assert sorted(set(k for q in y for k in q)) == list(range(s))
            inverses = []
            for ids in domains:
                # The actual columns at level zero are eval(q) tensor y(q).
                raw = [
                    [m[i][j] * int(wire in y[j]) for j in ids]
                    for wire in range(s)
                    for i in rows
                ]
                idx = list(range(len(raw)))
                x = old.old.inverse(raw, idx, list(range(len(ids))))
                assert x, (b, s, len(ids))
                sparse = []
                for j, u in zip(ids, x):
                    row = [[t // len(rows), rows[t % len(rows)], a] for t, a in u]
                    sparse.append([j, row])
                    for wire, i, a in row:
                        for h in H:
                            w = c[h][i]
                            target = b + sum(r != 0 for r in h)
                            assert w <= target
                            assert a * 7 ** (target - w) * 7**w == a * 7**target
                inverses.append([bitset(ids), sparse])
            out.append(dict(b=b, s=s, Y=y, X=inverses))
    return out


def branch(mask):
    return [r for q in (YES, NO) if (r := mask & q)]


def maximum(split):
    return [
        [max(prices(canonical(mask))[i][b] for mask in split) for b in range(4)]
        for i in range(2)
    ]


def obstruction(mask, common, info):
    # When can a delayed Z move target level zero off input level zero?
    if common[0][1] == info[0][1]:
        return []
    s = common[0][1] - 1
    samples = []
    for part in branch(mask):
        v, m, c = old.data(canonical(part))
        possible = []
        for i, h in enumerate(H):
            if h == zero:
                continue
            eligible = [j for j, w in enumerate(c[h]) if w <= 1]
            if s * len(eligible) < len(v):
                continue
            assert len(v) == 36 and s == 6 and h[0] == h[1] == 0
            assert [v[j] for j in eligible] == [(0, 0, r) for r in range(6)]
            line = [[m[j][r] for r in range(6)] for j in eligible]
            assert all(line[a][a] == 1 and not any(line[a][:a]) for a in range(6))
            possible.append(i)
        if possible:
            other = mask ^ part
            u = words(canonical(other))
            assert len(u) in (36, 66)
            if len(u) == 36:
                assert common[0][0] == 72 and len(u) > s
            else:
                # The six marks on the opposite side at z=5 force its Y
                # coefficients to vanish modulo seven, deleting a whole row.
                assert part == mask & NO and common[0][0] == 72
                _, tab, cost = old.data((6, 5))
                top = u.index((0, 0, 5))
                assert all(tab[top][j] == int(q[2] == 5) for j, q in enumerate(u))
                assert (
                    s * sum(w <= 1 and i != top for i, w in enumerate(cost[zero]))
                    == 60
                    < len(u)
                )
        samples.append([part, s, len(v), possible])
    return samples


def replay(p):
    for q in p["blocks"]:
        new = old.compile_block(tuple(q["shape"]))
        assert json.loads(json.dumps(new)) == q
    assert old.first_axis() == p["reflections"]
    assert [old.old.old.chart_checks(n)[1] for n in (3, 5, 6)] == p["translations"]


def run(times, inputs):
    p = get("recovery")
    t = perf_counter()
    charts = old.old.charts()
    assert json.loads(json.dumps(charts)) == p["charts"]
    assert [i for i, r in enumerate(charts) if (1, 1) in r[3][0][0]] == old.choices(YES)
    restrictions = addresses(charts)
    times["directions"] = perf_counter() - t
    t = perf_counter()
    menu = compile_all(p)
    programs = {(q["b"], q["s"]): q for q in menu}
    times["global"] = perf_counter() - t
    t = perf_counter()
    entries = []
    gains = Counter()
    for mask, addr in restrictions.items():
        split = branch(mask)
        common = prices(canonical(mask))
        informed = maximum(split)
        for i, parts, price in [(0, [mask], common), (1, split, informed)]:
            for b, s in enumerate(price[0]):
                domains = programs[b, s]["X"]
                assert all(
                    any(m & r == m for r, _ in domains)
                    for part in parts
                    for m, _ in restrictions[part]
                )
                # Fused at b=0,2,3 uses the same program. At one the
                # complete 72-letter fused schedule covers every address.
                if b != 1:
                    assert price[1][b] == s
                else:
                    assert price[1][b] == 2
        gains[tuple(common[0][b] - informed[0][b] for b in (0, 1))] += 1
        entries.append(
            dict(
                mask=mask,
                branches=split,
                addresses=addr,
                common=common,
                informed=informed,
                fixed_X=common,
                fixed_Y=informed[0],
                fixed_Z=informed[0],
                fixed_YZ=informed[1],
                lower=obstruction(mask, common, informed),
            )
        )
    times["restrictions"] = perf_counter() - t
    t = perf_counter()
    replay(p)
    times["newton"] = perf_counter() - t
    return dict(
        letters=FULL,
        menus=menu,
        cases=entries,
        prices=[[list(k), n] for k, n in sorted(gains.items())],
        prefixes=[[r["shape"], r["hist"]] for r in p["blocks"]],
        reflections=p["reflections"],
        translations=p["translations"],
        fused_72=p["blocks"][-1]["fused"]["coefficients"],
    )

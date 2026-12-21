"""Budget generating function in base 2**34, two exact rational subspaces."""

from fractions import Fraction as F
from functools import cache

from ..thirty.common import old
from ..twentynine.variations import insert, reduce_row, systems_for_exchange
from .common import old as latest


def count(pool, systems):
    ids = sorted(
        systems[0],
        key=lambda j: (
            min(
                [196716, 97, 48, 80, 113, 112, 196668, 196700].index(i)
                for i in systems[0][j]
            ),
            tuple(sorted(systems[0][j])),
        ),
    )
    last = {}
    for i, j in enumerate(ids):
        for r in systems:
            for x in r[j]:
                last[x] = i
    order = sorted(last, key=lambda x: (last[x], x))
    end = [last[i] for i in order]
    vectors = [
        tuple(tuple(row[j].get(x, F(0)) for x in order) for row in systems) for j in ids
    ]
    price = [sum(max(1, x.bit_length()) for x in pool[j][1]) for j in ids]

    @cache
    def add(rows, y):
        for p, r in rows:
            if y[p]:
                y = tuple(a - y[p] * b for a, b in zip(y, r))
        if not any(y):
            return None
        h = next(j for j, x in enumerate(y) if x)
        y = tuple(x / y[h] for x in y)
        return tuple(
            sorted(
                [(h, y)]
                + [
                    (p, tuple(a - r[h] * b for a, b in zip(r, y)) if r[h] else r)
                    for p, r in rows
                ]
            )
        )

    # No coefficient overflows. Even all combinations of eight rows
    # are less than 2**33. Bound intermediate coefficients by prefix size.
    from math import comb

    assert comb(len(ids), 8) < 2**34
    front = {(0, (), ()): 1}
    trace = []
    floor = min(price)
    for i, c in enumerate(price):
        nxt = {}
        dead = sum(t <= i for t in end)

        def prune(rows):
            return tuple((j, y) for j, y in rows if end[j] > i)

        for (used, u, v), val in front.items():
            for take in (0, 1):
                m = used + take
                if m < dead or m > 8 or m + len(ids) - i - 1 < 8:
                    continue
                a, b = u, v
                if take:
                    a = add(a, vectors[i][0])
                    if a is None:
                        continue
                    b = add(b, vectors[i][1])
                    if b is None:
                        continue
                x, y = prune(a), prune(b)
                if len(x) != m - dead or len(y) != m - dead:
                    continue
                key = m, x, y
                nxt[key] = nxt.get(key, 0) + (val << (34 * take * (c - floor)))
        trace.append(len(nxt))
        front = nxt
        if add.cache_info().currsize > 350000:
            add.cache_clear()
    assert len(front) == 1
    val = front[8, (), ()]
    hist = [
        [8 * floor + i, z]
        for i in range((val.bit_length() + 33) // 34)
        if (z := (val >> (34 * i)) % 2**34)
    ]
    control = latest("variations")
    assert sum(t for c, t in hist) == control["count"]
    assert sum(c * t for c, t in hist) == control["total_bits"]
    assert hist[0] == [control["min_bits"], control["ties"]]
    # Separate loss game. Install a basis plus a common reserve.
    from ..twentynine.variations import rank

    base = control["example"]

    def survives(chosen):
        return all(
            rank([sys[j] for j in chosen if j != lost]) == 8
            for lost in chosen
            for sys in systems
        )

    repairs = []
    for j in base:
        repairs.append(
            [
                j,
                sorted(
                    i
                    for i in ids
                    if i not in base
                    and all(
                        rank([sys[k] for k in base if k != j] + [sys[i]]) == 8
                        for sys in systems
                    )
                ),
            ]
        )
    from itertools import combinations

    for m in range(1, 9):
        ok = [
            v
            for v in combinations([j for j in ids if j not in base], m)
            if all(set(v) & set(t) for _, t in repairs)
        ]
        if ok:
            break
    extra = min(ok, key=lambda v: (sum(price[ids.index(j)] for j in v), v))
    assert survives(base + list(extra))
    return dict(
        front=trace,
        hist=hist,
        base=base,
        repairs=repairs,
        reserves=extra,
        ties_size=len(ok),
        bill=hist[0][0] + sum(price[ids.index(j)] for j in extra),
    )


def run(times, inputs):
    pool, systems, *_ = systems_for_exchange(times)
    data = old("variations")
    R = []
    for sys in systems:
        t = {}
        for i in data["prefix"]:
            assert insert(t, sys[i])
        R.append({i: reduce_row(t, sys[i]) for i in data["live"]})
    return count(pool, R)

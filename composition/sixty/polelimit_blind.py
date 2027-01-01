"""Late public caps with the erasure law also hidden until the terminal purchase."""

import argparse
import json
from functools import lru_cache, reduce
from itertools import combinations
from operator import or_
from pathlib import Path

from composition.fiftyeight.priority import decode
from composition.fiftyseven.contextdate import labels

from .polelimit_cap import (
    ALL,
    PANELS,
    PART,
    THREE,
    TWO,
    clauses,
    component,
    policies,
    questions,
    schedules,
    solve,
    validate,
)
from .polelimit_front import load, traces

SPECIAL = [decode("dfh"), decode("bdf")]
ENDPOINTS = [4, 9, 15, 19, 21, 23, 25, 26, 27]
PRICE = dict(zip(ENDPOINTS, range(7, 16), strict=True))
PRICE[20] = 11


def requests():
    # A tag must select the very same terminal history at all caps within a level.
    first = {}
    event = {(t, k): [] for t in SPECIAL for k in range(28)}
    data = load()
    laws = schedules()
    for phase in (3, 4):
        rows, _ = traces(data, phase)
        archived = load("polelimit_front")["bill"][str(phase)]
        for model in ("one", "together", "two", "frozen"):
            policy = archived.get(model, archived["two"])
            stage = {entry["key"]: j for j, entry in enumerate(policy["steps"], 1)}
            for side in (0, -1, 1):
                objective = ("one", "together", "two", "frozen").index(model)

                def code(row, objective=objective, side=side, stage=stage):
                    slot = row[objective]
                    slope = side * slot[2 + (side > 0)][0][0] if side else 0
                    return stage[slot[0]], slope

                prices = {
                    s: {t: code(row) for t, row in group.items()}
                    for s, group in rows.items()
                    if group and all(row[objective] for row in group.values())
                }
                pairs = {
                    ALL ^ s: d[ALL ^ s] for s, d in prices.items() if len(d) == 1 and s
                }
                ranks = sorted(pairs.values())
                assert len(ranks) == 27
                assert sorted(pairs, key=pairs.get) == laws[phase]
                assert all(
                    code(row) >= pairs[t]
                    for s, g in rows.items()
                    if s
                    for t, row in g.items()
                    if row[objective]
                )
                cuts = [(0, 0), *ranks, (10**6, 0)]
                for s, options in prices.items():
                    if s and len(options) == 3:
                        t = s ^ ALL
                        winner = min(options, key=options.get)
                        first.setdefault(t, set()).add(winner)
                        if t not in SPECIAL:
                            continue
                        for k in range(28):
                            base = min(options.values())
                            if base >= cuts[k + 1]:
                                valid = {1 << i for i in range(9) if t >> i & 1}
                            else:
                                valid = {
                                    v
                                    for v, p in options.items()
                                    if p <= max(cuts[k], base)
                                }
                            event[t, k].append(valid)
    assert len(first) == 18 and sorted(
        t for t, x in first.items() if len(x) > 1
    ) == sorted(SPECIAL)

    @lru_cache(None)
    def need(t, levels):
        # Minimal intersections of a legal final triple with the three exemptions.
        req = [a for k in levels for a in event[t, k]]
        out = []
        for m in sorted(range(512), key=int.bit_count):
            if m & ~t or any(a & ~m == 0 for a in out):
                continue
            if all(any(not v & ~m for v in group) for group in req):
                out.append(m)
        assert out
        return out

    for (t, k), series in event.items():
        # The hidden erasure objection applies even with the noise rule fixed.
        for j in range(12):
            for m in [q for q in range(512) if not q & ~t]:
                single = all(any(not v & ~m for v in group) for group in series[j::12])
                assert single == any(not a & ~m for a in need(t, (k,)))
    return first, need


@lru_cache(None)
def reserve_hits(p, q, t):
    _, map6 = component(p, q)
    return sum(1 << j for j, seq in enumerate(PANELS) if any(map6[x] == t for x in seq))


def edge_relax(part, sets, need, construct=False):
    extra = {}
    for t in SPECIAL:
        extra[t] = {}
        for i, p in enumerate(part):
            if t & p:
                continue
            bank, _ = component(part[i - 2], part[i - 1])
            row = []
            for w in sets:
                a = need(t, w)
                if a == [t]:
                    if construct:
                        support = reserve_hits(part[i - 2], part[i - 1], t)
                    else:
                        x, y, z = [bank[j] for j in bank if not j & ~t]
                        support = x & y & z
                else:
                    support = reduce(
                        or_,
                        [
                            code
                            for j, code in bank.items()
                            if any(not v & ~j for v in a)
                        ],
                        0,
                    )
                row.append(support)
            extra[t][i] = tuple(row)
    return extra


@lru_cache(None)
def forced_price(part, i, t):
    # Recompute the size of each local edge union, requiring the literal triple t.
    _, rows = component(part[i - 2], part[i - 1])
    target = next(m for m, x in rows.items() if x == t)
    basis = [v for v in TWO if v < 64]

    def mask(t):
        return sum(1 << j for j, u in enumerate(basis) if u & ~t == 0)

    costs = {mask(target): 1}
    for v in (v for v in THREE if v < 64 and v != target):
        q = mask(v)
        for m, c in list(costs.items()):
            costs[q | m] = min(costs.get(q | m, 20), c + 1)
    price = [0] * 8
    for k, seq in enumerate(PANELS):
        m = reduce(or_, map(mask, seq))
        c = costs.get(m)
        if c:
            for p in range(c, 8):
                price[p] |= 1 << k
    return price


def groups(levels, m, r):
    if not levels:
        if m == 0:
            yield ()
        return
    if not m or len(levels) < m:
        return
    low, *tail = levels
    bound = PRICE[low] + r
    opts = [v for v in tail if PRICE[v] + (v == 25) <= bound]
    for size in range(len(opts) + 1):
        for add in combinations(opts, size):
            w = (low, *add)
            for rem in groups([v for v in tail if v not in w], m - 1, r):
                yield (w,) + rem


def reject(need, x, m, r):
    viable = [
        i
        for i, part in enumerate(PART)
        if all(any(not p & t for p in part) for t in SPECIAL)
    ]

    @lru_cache(None)
    def ok(j, k, p):
        return p >= 15 or bool(solve(clauses(PART[j], questions(x, k)), p))

    count = 0
    loose = 0
    repairs = []
    for sets in groups(sorted(PRICE), m, r):
        count += 1
        levels = [(max(w) + (max(w) == 25), r + PRICE[min(w)]) for w in sets]
        screen = [j for j in viable if all(ok(j, k, p) for k, p in levels)]
        loose += bool(screen)
        for j in screen:
            part = PART[j]
            opts = edge_relax(part, sets, need)
            if policies(part, x, levels, opts):
                block = [
                    (l, t)
                    for l, w in enumerate(sets)
                    for t in SPECIAL
                    if need(t, w) == [t]
                ]
                assert len(block) == 1
                l, t = block[0]
                (i,) = [i for i, v in enumerate(part) if not v & t]
                assert not policies(
                    part, x, levels, opts, {(i, l): forced_price(part, i, t)}
                )
                repairs.append([list(map(labels, part)), sets, labels(t), l])
    return {
        "partitions": len(viable),
        "groupings": count,
        "screened": loose,
        "require_triple": repairs,
    }


def attain(part, x, program, need):
    sets = []
    start = 0
    for k, p in program:
        sets.append(tuple(range(start, k + 1)))
        start = k + 1
    levels = [(k + (k == 25), p) for k, p in program]
    owners, drawings = policies(part, x, levels, edge_relax(part, sets, need, True))
    extra = {}
    for t in SPECIAL:
        i = owners.pop(t)
        assert not t & part[i]
        saved = []
        for w, panels in zip(sets, drawings, strict=True):
            saved.append(
                labels(
                    next(q for q in panels[i] if any(not v & ~q for v in need(t, w)))
                )
            )
        extra[labels(t)] = [i, saved]
    plan = validate(part, x, levels, (owners, drawings))
    for t, w in zip(plan["tags"], sets, strict=True):
        t[0] = max(w)
    return {**plan, "extra": extra}


def run():
    x = schedules()[4]
    first, need = requests()
    claims = {
        "1": (0, [(27, 15)]),
        "2": (0, [(19, 11), (27, 15)]),
        "3": (2, [(15, 10), (23, 13), (27, 15)]),
        "4": (54, [(4, 9), (15, 10), (23, 12), (27, 15)]),
        "8": (
            31,
            [
                (4, 8),
                (9, 9),
                (15, 10),
                (19, 11),
                (21, 12),
                (23, 13),
                (25, 14),
                (27, 15),
            ],
        ),
    }
    programs = {m: attain(PART[i], x, plan, need) for m, (i, plan) in claims.items()}
    y = schedules()[3]
    assert all(set(y[:k]) | set(x[:k]) == set(x[: k + (k == 25)]) for k in PRICE)
    return {
        "bill_orders_checked": 24,
        "minima": {
            labels(s): list(map(labels, sorted(group))) for s, group in first.items()
        },
        "demand": {
            labels(t): [list(map(labels, need(t, (k,)))) for k in range(28)]
            for t in SPECIAL
        },
        "lower_3": reject(need, x, 3, 2),
        "lower_7": reject(need, x, 7, 1),
        "policy": programs,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, separators=(",", ":")) + "\n")

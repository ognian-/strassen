"""Price one physical branching schedule across every service deadline."""

import json
from collections import defaultdict
from itertools import product
from math import comb
from pathlib import Path

from ..fortyseven.common import past
from ._stems import bits, count, execute, parse, prefix_groups, scripts, separate
from .loops import inverse, o

CHOICES = Path(__file__).with_name("_trips538.json")
ALL = (1 << 64) - 1
SIX = (41, 45, 47, 25, 46, 54)


def subsets(items):
    for i in range(1 << len(items)):
        yield tuple(items[j] for j in bits(i))


def union(fields):
    w = 0
    for v in fields:
        w |= v
    return w


def pairs(first, last):
    k, m = first
    l, n = last
    parent = dict(zip(l, k, strict=True))
    assert all(parent[b] == a for a, b in zip(k, l, strict=True))
    early = [i for i, x in enumerate(m) if x.bit_count() >= 2]
    late = [i for i, x in enumerate(n) if x.bit_count() >= 2]
    plans = set()
    for P in subsets(early):
        for S in subsets([i for i in late if parent[i] in P]):
            plans.add((union(m[i] for i in P), union(n[i] for i in S), len(P), len(S)))
    return sorted(plans), [
        [i, m[i], [[j, n[j]] for j in late if parent[j] == i]] for i in early
    ]


def frontier(options, requests):
    by = {}
    for e, l, c, d in options:
        x = c + (requests & ~e).bit_count()
        y = d + (requests & ~l).bit_count()
        if x not in by or y < by[x]:
            by[x] = y
    out = []
    for x, y in sorted(by.items()):
        if not out or y < out[-1][1]:
            out.append([x, y])
    return out


def subsets_bill(options, table):
    # Interchangeable names have the same menu of nonprivate offers.
    groups = defaultdict(list)
    for i in range(64):
        key = tuple(
            (a, tuple(b for b, y in children if y >> i & 1))
            for a, x, children in table
            if x >> i & 1
        )
        groups[key].append(i)
    sizes = [len(g) for g in groups.values()]
    failed = [0] * 65
    example = None
    tally = 0
    # Retain exact multiplicities. Names in the same class may still
    # require different private purchases if their class is uncovered.
    masks = [
        [sum(1 << i for i in g[:k]) for k in range(len(g) + 1)] for g in groups.values()
    ]
    C = [[comb(n, k) for k in range(n + 1)] for n in sizes]
    for v in product(*(range(n + 1) for n in sizes)):
        mask = 0
        z = 1
        for j, k in enumerate(v):
            mask |= masks[j][k]
            z *= C[j][k]
        tally += z
        f = frontier(options, mask)
        if len(f) > 1:
            failed[sum(v)] += z
            rec = (sum(v), list(bits(mask)), f)
            if example is None or rec < example:
                example = rec
    assert tally == 1 << 64
    return {"types": list(groups.values()), "failed": failed, "example": example}


def clocks(paths, tape, witnesses):
    intervals = prefix_groups(paths, tape)
    saved = []
    cut = {}
    profiles = [[] for w in witnesses]
    for t, keys, masks in intervals:
        p, gaps, rem = separate(masks, ALL)
        assert not rem and union(gaps) == ALL
        assert (
            p.bit_count() == len(gaps) and max((p & m).bit_count() for m in masks) == 1
        )
        begin = saved[-1][0] + 1 if saved else 0
        saved.append([t, p, len(gaps)])
        for s in range(begin, t + 1):
            cut[s] = (keys, masks)
        for v, w in zip(profiles, witnesses, strict=True):
            assert [paths[i][0] for i in w] == list(range(64))
            x = len({keys[i] for i in w}) - len(gaps)
            assert x >= 0
            v.extend([s, x] for s in range(begin, t + 1) if x)
    return saved, cut, profiles


def study(cut):
    table = {}
    targets = sum(1 << i for i in SIX)
    for t in (38, 39, 40, 41, 42, 43):
        plans, rows = pairs(cut[t], cut[44])
        table[str(t)] = {
            "shared": rows,
            "all": frontier(plans, ALL),
            "six": frontier(plans, targets),
            "census": subsets_bill(plans, rows),
        }
    # Show branching at 42,43,44 on the six individually priced demands.
    restricted = []
    for t in (42, 43, 44):
        keys, _ = cut[t]
        restricted.append(keys)
    return table, restricted


def run(times=None, inputs=None):
    raw = execute()
    P, pairs_, programs, txt = o.jobs()
    witness = json.loads(CHOICES.read_text())
    out = []
    for a, (r, w, line, solutions, previous) in enumerate(
        zip(
            parse(raw),
            programs,
            txt.splitlines()[-2:],
            witness,
            past(57, "outwalk"),
            strict=True,
        )
    ):
        tape = tuple(map(int, line.split()[1:]))
        paths = scripts(r, tape)
        terminal = o.s.history(*P, w)["terminal"]
        assert r["price"] == previous["timing"]["appointments"]
        for k, j, path in paths:
            block = [o.decode(pairs_, w[j][0], e) for e in path + tuple(inverse(path))]
            total = w[:j] + block + w[j:]
            assert not o.s.ledger(total)
            assert r["price"][k][0] in pairs_[abs(path[-1])]
            assert o.s.history(*P, total, {j: j + len(block)})["terminal"] == terminal
        prices, cut, profiles = clocks(paths, tape, solutions)
        result = {
            "reached": count(r),
            "names": [x[0] for x in r["price"]],
            "scripts": paths,
            "costs": prices,
            "schedules": profiles,
        }
        if a == 0:
            bills, keys = study(cut)
            result.update(
                {
                    "pairs": bills,
                    "routes": [
                        [i, [v[i] for v in keys]]
                        for i, p in enumerate(paths)
                        if p[0] in SIX
                    ],
                }
            )
        out.append(result)
    return out

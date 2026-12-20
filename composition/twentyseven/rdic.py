"""Minimum extra reset memory on optimal and all fee-65 histories."""

from collections import Counter, defaultdict
from functools import lru_cache, reduce
from itertools import combinations
from operator import and_
from time import perf_counter
from zlib import decompress

from ..twentysix import rdic as old
from .common import XXV, get
from .union import positions

INFTY = 10**4
TRIPLES = list(combinations(range(47), 3))


def fee(x, pred):
    return 1 + x.bit_count() + 3 * sum(bool(x & p) for p in pred[:6])


def parse(panel, prior, p, t):
    # Role j restores the j-th physical row of the sorted initial triple.
    # Probes are indexed in global addresses throughout.
    seq = decompress(bytes.fromhex(panel["results"][p]["allowed"][t]))
    cases = prior["policies"][p][t]
    roots = {i: (z, o, f) for i, z, o, f in cases["rows"]}
    missed = dict(cases["impossible"])
    constants = 0
    data = []
    for i, tri in enumerate(TRIPLES):
        v = seq[i * 44 : i * 44 + 44]
        if not min(v):
            assert [j for j, x in enumerate(v) if not x] == missed[i]
            continue
        if reduce(and_, v):
            constants += 1
            continue
        s = (1 << 47) - 1 - sum(1 << j for j in tri)
        labels = list(positions(s))
        key = (s, *(sum(1 << j for j, m in zip(labels, v) if m >> c & 1) for c in range(3)))
        data.append((i, key, *roots[i]))
    assert len(data) == len(roots) and len(roots) + len(missed) + constants == len(TRIPLES)
    return data


def terminal(key):
    s, a, b, c = key
    return s == a or s == b or s == c


def children(key, x):
    return tuple(y & x for y in key), tuple(y & ~x for y in key)


def engine(pred):
    @lru_cache(None)
    def splits(s):
        return [(x, fee(x, pred)) for x in sorted({s & t for p in pred for t in (p, ~p)} - {0, s})]

    @lru_cache(None)
    def opt(key, r):
        if terminal(key):
            return 0, 0
        if r < 0:
            return INFTY, 0
        best = (INFTY, 0)
        for x, c in splits(key[0]):
            if c >= best[0]:
                continue
            u, v = children(key, x)
            a = opt(u, r - 1)[0]
            if c + a >= best[0]:
                continue
            best = min(best, (c + max(a, opt(v, r)[0]), x))
        return best

    return splits, opt


def history(data, pred):
    active = defaultdict(set)
    leaves = Counter()
    for i, key, z, o, f in data:
        labels = list(positions(key[0]))

        def trace(k, r, w):
            if type(w) is int:
                assert terminal(k)
                assert k[(-w).bit_length()] == k[0]
                leaves[r] += 1
                return 0
            loc, a, b = w
            x = sum(1 << labels[i] for i in positions(loc))
            assert r >= 0 and x and x != k[0] and any(k[0] & t == x for p in pred for t in (p, ~p))
            active[k].add((r, x))
            u, v = children(k, x)
            return fee(x, pred) + max(trace(u, r - 1, a), trace(v, r, b))

        assert trace(key, 1, o[-1]) == o[0]
    assert all(len(acts) == 1 for acts in active.values())
    return dict(
        observations=len(active),
        visits=sum(leaves.values()) - len(data),
        leaves=sorted(leaves.items()),
        extra=0,
    )


def closure(data, splits, opt, cap):
    # For every suffix descriptor and every attained budget, retain all
    # fee-viable continuations. A bit at price b means b can still be spent.
    levels = [defaultdict(lambda: [0, 0]) for _ in range(45)]
    roots = {k: o[0] for i, k, z, o, f in data}
    for k, f in roots.items():
        levels[44][k][1] = 1 << (cap if cap else f)
    visits = Counter()
    gaps = Counter()
    pairs = Counter()
    controls = Counter()
    extra = []
    arrows = 0
    for n in range(44, 0, -1):
        for k, limits in levels[n].items():
            f0, x0 = opt(k, 0)
            f1, x1 = opt(k, 1)
            assert f1 <= f0 and f1 < INFTY
            if limits[0] and limits[1]:
                a, b = ((x & -x).bit_length() - 1 for x in limits)
                assert a >= f0 and b >= f1
                pairs[f0, f1] += 1
                if b < f0:
                    extra.append([k, a, b, f0, f1, x0, x1])
                    gaps[f0 - b] += 1
            for r, L in enumerate(limits):
                if not L:
                    continue
                visits[r] += 1
                if not r:
                    continue
                if f0 == INFTY:
                    controls["zero_infeasible"] += 1
                elif L & ((1 << f0) - 1):
                    controls["zero_over"] += 1
            # Verify closure under each selected optimal transition, even
            # where a state may be shared by ignoring a spare reset.
            for r, L in enumerate(limits):
                if not L:
                    continue
                chosen = opt(k, r)[1]
                for x, c in splits(k[0]):
                    if not L >> c:
                        continue
                    u, v = children(k, x)
                    price = max(opt(u, r - 1)[0], opt(v, r)[0])
                    carry = (L >> c) & -(1 << price)
                    if x == chosen:
                        assert carry == L >> c
                    if not carry:
                        continue
                    arrows += 1
                    for y, t in ((u, r - 1), (v, r)):
                        if not terminal(y):
                            assert t >= 0
                            levels[y[0].bit_count()][y][t] |= carry

    def trace(key, r, budget):
        if key[0].bit_count() == 44:
            assert r == 1 and budget == (cap if cap else roots[key])
            return [next(i for i, k, z, o, f in data if k == key), budget]
        for n in range(key[0].bit_count() + 1, 45):
            for k, limits in levels[n].items():
                if any(x & ~y for x, y in zip(key, k)):
                    continue
                for x, c in splits(k[0]):
                    m = int(x == key[0])
                    pr = r + m
                    if pr > 1 or not limits[pr] >> (budget + c) & 1:
                        continue
                    u, v = children(k, x)
                    if (u if m else v) != key:
                        continue
                    if max(opt(u, pr - 1)[0], opt(v, pr)[0]) <= budget:
                        return trace(k, pr, budget + c) + [[x, m, c]]
        raise ArithmeticError("history")

    examples = []
    for k, a, b, f0, f1, x0, x1 in extra[:2]:
        examples.append([trace(k, 0, a), trace(k, 1, b)])
    shared = sum(pairs.values())
    total = sum(visits.values()) - shared
    return dict(
        cap=cap,
        roots=len(roots),
        histories=sum(x.bit_count() for g in levels for v in g.values() for x in v),
        observations=total,
        split=len(extra),
        states=total + len(extra),
        both=shared,
        transitions=arrows,
        differences=sorted(gaps.items()),
        distinct_fees=sum(n for (a, b), n in pairs.items() if a > b),
        zero=controls,
        required=extra,
        examples=examples,
    )


def physical(data, splits, opt, cap):
    """Keep the original address names of all still-available actions."""
    tiers = [defaultdict(lambda: [0, 0]) for _ in range(45)]
    for i, k, z, o, f in data:
        tiers[44][i, k][1] |= 1 << (cap if cap else o[0])
    observations = both = hidden = 0
    needed = []
    for n in range(44, 0, -1):
        seen = {}
        for (i, key), budgets in tiers[n].items():
            action = tuple((a, m) for a, m in zip(TRIPLES[i], key[1:]) if m)
            observation = (key[0], action)
            f0, _ = opt(key, 0)
            f1, _ = opt(key, 1)
            token = seen.setdefault(observation, [f0, f1, 0, 0])
            assert token[:2] == [f0, f1]
            token[2] |= budgets[0]
            token[3] |= budgets[1]
            for x, c in splits(key[0]):
                u, v = children(key, x)
                for r, b in enumerate(budgets):
                    if not b >> c:
                        continue
                    threshold = max(opt(u, r - 1)[0], opt(v, r)[0])
                    levels = (b >> c) & -(1 << threshold)
                    if not levels:
                        continue
                    for y, t in ((u, r - 1), (v, r)):
                        if not terminal(y):
                            assert t >= 0
                            tiers[y[0].bit_count()][i, y][t] |= levels
        observations += len(seen)
        hidden += len(tiers[n]) - len(seen)
        tiers[n].clear()
        for descriptor, (f0, f1, b0, b1) in seen.items():
            if not (b0 and b1):
                continue
            both += 1
            a, b = ((x & -x).bit_length() - 1 for x in (b0, b1))
            assert f0 <= a and f1 <= b
            if f0 > b:
                needed.append([descriptor, a, b, f0, f1])
    return dict(
        observations=observations,
        both=both,
        unavailable_removed=hidden,
        split=len(needed),
        states=observations + len(needed),
        required=needed,
    )


def run(times, inputs):
    started = perf_counter()
    panel = get("rdic", XXV)
    prior = get("rdic")
    swaps = [(x, v) for x, v in prior["repairs"] if v]
    assert len(swaps) == 96 and sum(len(v) for x, v in swaps) == 258
    adequate = dict(panel["supports"])
    exact = [m for m, x in panel["supports"] if not x and m.bit_count() == 40]
    assert len(exact) == 113 and exact == prior["exact"]
    for x, targets in prior["repairs"]:
        assert adequate[x] == 1 and adequate[x | 1 << 15] == 0
        assert [y for y in exact if (x ^ y).bit_count() == 2] == targets
        assert all(y & ~x == 1 << 15 for y in targets)
    for result, t in zip(panel["results"], panel["tables"]):
        assert old.old.certify(panel["tables"][0], t)["allowed"] == result["allowed"]
    times["menus"] = perf_counter() - started
    started = perf_counter()
    pred = old.masks(panel["keys"])
    splits, opt = engine(pred)
    out = {}
    combined = []
    for p in (0, 1):
        for task in range(4):
            cases = parse(panel, prior, p, task)
            info = prior["policies"][p][task]
            for i, k, z, o, f in cases:
                assert (opt(k, 0)[0], opt(k, 1)[0]) == (z[0] if z else INFTY, o[0])
            assert max(o[0] for i, k, z, o, f in cases) == 65
            out[f"{p}_{task}"] = dict(
                missed=info["impossible"],
                control=info["costs"],
                rooted=history(cases, pred),
                all=closure(cases, splits, opt, 65),
                optimal=closure(cases, splits, opt, 0),
            )
            combined += cases
    times["profiles"] = perf_counter() - started
    started = perf_counter()
    out["combined"] = dict(
        rooted=history(combined, pred),
        all=closure(combined, splits, opt, 65),
        optimal=closure(combined, splits, opt, 0),
        physical=physical(combined, splits, opt, 65),
        physical_optimal=physical(combined, splits, opt, 0),
    )
    times["combined"] = perf_counter() - started
    return dict(
        panels=out,
        supports=[len(exact), len(swaps), sum(len(v) for x, v in swaps)],
        states=opt.cache_info().currsize,
    )

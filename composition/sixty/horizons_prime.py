"""Prefix service and sensed bits on the actual fourteen-priority register."""

from collections import Counter
from itertools import combinations

import numpy as np

from ..fiftyseven import horizons_advice as adv
from ..liv_pilot.chronology import FRACTIONS


def register(n=106496):
    x = 2
    word = []
    for _ in range(n):
        for j, (a, b) in enumerate(FRACTIONS, 1):
            if x % b == 0:
                x = x // b * a
                word.append(j)
                break
    assert len(word) == n
    return word


def split(g, mask):
    """Mask induces a bipartite graph iff the forced two colors are consistent."""
    left = right = 0
    rem = mask
    while rem:
        queue = rem & -rem
        rem ^= queue
        while queue:
            left |= queue
            nbrs = 0
            while queue:
                s = queue & -queue
                nbrs |= g[s.bit_length() - 1]
                queue ^= s
            if left & nbrs:
                return None
            queue = rem & nbrs
            rem ^= queue
            left, right = right, left
    return left, right


def mono(g, mask):
    return not any(g[v] & mask for v in adv.vertices(mask))


def prefix(short, joint):
    groups = {}
    for i, t in enumerate(zip(short, joint, strict=True)):
        groups[t] = groups.get(t, 0) | (1 << i)
    allbits = (1 << len(short)) - 1
    best, count, census = None, 0, Counter()
    for t in range(1 << (len(groups) - 1)):
        mask = sum(c for i, c in enumerate(groups.values()) if t >> i & 1)
        sides = [mask, allbits ^ mask]
        parts = [split(joint, c) for c in sides]
        if None in parts:
            continue
        count += 1
        stop = [mono(short, c) for c in sides]
        cost = sum(c.bit_count() * (2 - d) for c, d in zip(sides, stop, strict=True))
        census[cost] += 1
        candidate = (cost, stop, parts)
        if best is None or candidate < best:
            best = candidate
    return {
        "types": [list(adv.vertices(x)) for x in groups.values()],
        "feasible": count,
        "census": sorted(census.items()),
        "cost": best[0],
        "stop": best[1],
        "bits": [[list(adv.vertices(t)) for t in pair] for pair in best[2]],
    }


def matrix(short, joint, rows, periods):
    """Compare parity and each possible threshold on one priority increment."""
    full = (1 << len(rows)) - 1
    out = {}
    early = [0] * len(rows)

    def thin(g, sets):
        return [
            sum(1 << l for l, m in enumerate(sets) if m & g[(x & -x).bit_length() - 1])
            for x in sets
        ]

    labels = {x: i for i, x in enumerate(dict.fromkeys(zip(short, joint, strict=True)))}
    reps = [
        sum(1 << j for j, z in enumerate(zip(short, joint, strict=True)) if k == z)
        for k in labels
    ]
    incidence = thin(joint, reps)
    lst = [t for t in range(1 << len(reps)) if split(incidence, t) is not None]
    largest = [t for t in lst if not any(t != v and (t | v) == v for v in lst)]
    side = [
        (x, y) for x, y in combinations(largest, 2) if x | y == (1 << len(reps)) - 1
    ]
    viable = [
        sum(1 << j for j, (x, y) in enumerate(side) if not m & ~x or not m & ~y)
        for m in range(1 << len(reps))
    ]
    bytype = [1 << labels[x] for x in zip(short, joint, strict=True)]
    stop = thin(short, reps)
    fast = [
        (x, y, mono(stop, y))
        for x in lst
        if mono(stop, x)
        for y in lst
        if x | y == (1 << len(reps)) - 1
    ]
    viable_fast = [
        sum(1 << j for j, (x, y, _) in enumerate(fast) if not m & ~x or not m & ~y)
        for m in range(1 << len(reps))
    ]
    arbitrary = {
        "sides": len(side),
        "advance": 0,
        "witness": None,
        "reached": 0,
        "earliest": None,
        "mincost": 256,
        "best": None,
    }
    prior = {}

    def reach(later, n, g):
        allbits = (1 << n) - 1
        good = []
        for x in range(1 << n):
            if split(g, x) is None:
                continue
            u = x
            while True:
                y = (allbits ^ x) | u
                if x < y and split(later, x | (y << n)) is not None:
                    good.append((x, y))
                if not u:
                    break
                u = (u - 1) & x
        # The reached answer depends only on the two supports, which can
        # include the same type on opposite sides. Precompute membership.
        return good, {}

    for j in range(1, 129):
        for a, b in periods:
            if j <= a.shape[1]:
                new = adv.graph(a[:, j - 1 : j], b[:, j - 1 : j])
                early = [x | y for x, y in zip(early, new, strict=True)]
        # Project onto the common false twins of short, full and early
        # obligations. A split twin group has one copy on either side.
        blocked = split(early, full) is None
        twins = {}
        for i, k in enumerate(
            zip(short, joint, [0] * len(rows) if blocked else early, strict=True)
        ):
            twins[k] = twins.get(k, 0) | (1 << i)
        parts = list(twins.values())
        n = len(parts)
        g = thin(joint, parts)
        h = thin(short, parts)
        f = thin(early, parts)
        later = [x | (y << n) for x, y in zip(g, f, strict=True)] + [
            y | (x << n) for x, y in zip(g, f, strict=True)
        ]
        cache = {}
        if not blocked:
            names = [
                1 << t
                for i in range(len(rows))
                for t, v in enumerate(parts)
                if v >> i & 1
            ]
            if tuple(later) not in prior:
                prior[tuple(later)] = reach(later, n, g)
            offers, wide = prior[tuple(later)]

        def visit(
            mask,
            name,
            i,
            q,
            j=j,
            parts=parts,
            cache=cache,
            g=g,
            h=h,
            later=later,
            n=n,
            blocked=blocked,
        ):
            mask = min(mask, full ^ mask)
            a = b = 0
            for t, p in enumerate(parts):
                if mask & p:
                    a |= 1 << t
                if mask & p != p:
                    b |= 1 << t
            key = a | (b << n)
            if key not in cache:
                if split(g, a) is None or split(g, b) is None:
                    cache[key] = None
                else:
                    cache[key] = (
                        mono(h, a),
                        mono(h, b),
                        not blocked and split(later, key) is not None,
                    )
            v = cache[key]
            d = out.setdefault(
                name,
                {
                    "advance": 0,
                    "reached": 0,
                    "mincost": 257,
                    "best": None,
                    "first_reached": None,
                },
            )
            if v is not None:
                cost = 256 - v[0] * mask.bit_count() - v[1] * (128 - mask.bit_count())
                d["advance"] += 1
                if cost < d["mincost"]:
                    d.update(mincost=cost, best=[i, j, q])
                if v[2]:
                    d["reached"] += 1
                    if d["first_reached"] is None:
                        d["first_reached"] = [i, j, q]

        for i in range(j):
            vals = rows[:, j] - rows[:, i]
            par = int.from_bytes(np.packbits(vals % 2, bitorder="little"), "little")
            visit(par, "parity", i, None)
            if i == 0:
                visit(par, "old_elapsed", i, None)
            masks = {}
            for t, v in enumerate(vals.tolist()):
                masks[v] = masks.get(v, 0) | (1 << t)
            multi = {}
            for t, v in enumerate(vals.tolist()):
                multi[v] = multi.get(v, 0) | bytype[t]
            choices = (1 << len(side)) - 1
            for z in multi.values():
                choices &= viable[z]
                if not choices:
                    break
            if choices:
                arbitrary["advance"] += 1
                flags = (1 << len(fast)) - 1
                for z in multi.values():
                    flags &= viable_fast[z]
                for ix in adv.vertices(flags):
                    x, _y, stop2 = fast[ix]
                    cost = (
                        128
                        if stop2
                        else 128
                        + sum(masks[v].bit_count() for v, z in multi.items() if z & ~x)
                    )
                    if cost < arbitrary["mincost"]:
                        arbitrary.update(
                            mincost=cost,
                            best=[
                                i,
                                j,
                                sorted(v for v, z in multi.items() if not z & ~x),
                            ],
                        )
                if not blocked:
                    setby = {}
                    for r, v in enumerate(vals.tolist()):
                        setby[v] = setby.get(v, 0) | names[r]
                    meet = (1 << len(offers)) - 1
                    for z in setby.values():
                        if z not in wide:
                            wide[z] = sum(
                                1 << p
                                for p, (x, y) in enumerate(offers)
                                if not z & ~x or not z & ~y
                            )
                        meet &= wide[z]
                        if not meet:
                            break
                    if meet:
                        arbitrary["reached"] += 1
                        if arbitrary["earliest"] is None:
                            x, _ = offers[(meet & -meet).bit_length() - 1]
                            arbitrary["earliest"] = [
                                i,
                                j,
                                sorted(v for v, z in setby.items() if not z & ~x),
                            ]
                if arbitrary["witness"] is None:
                    x, _y = side[(choices & -choices).bit_length() - 1]
                    arbitrary["witness"] = [
                        i,
                        j,
                        sorted(v for v, z in multi.items() if not z & ~x),
                    ]
            m = 0
            for v in sorted(masks)[:-1]:
                m |= masks[v]
                visit(m, "threshold", i, v)
    for d in out.values():
        if not d["advance"]:
            d["mincost"] = None
    out["arbitrary"] = arbitrary
    return out


def run():
    result = []
    word = register()
    for off in [73728, 90112]:
        rows = adv.windows(word, off)
        trials = [adv.boxes(rows, h, k, 2) for h, k in [(64, 33), (128, 64)]]
        costs = [c for c, a, b in trials]
        periods = [(a, b) for c, a, b in trials]
        short, long = [adv.graph(a, b) for a, b in periods]
        joint = [x | y for x, y in zip(short, long, strict=True)]
        cliques = []
        for g in (short, long, joint):
            colors, clique = adv.bounds(g)
            assert len(colors) == len(clique)
            assert all(g[i] >> j & 1 for i, j in combinations(clique, 2))
            cliques.append(clique)
        code = prefix(short, joint)
        clocks = matrix(short, joint, rows, periods)
        for stop, pair in zip(code["stop"], code["bits"], strict=True):
            for ids in [*pair, *([pair[0] + pair[1]] if stop else [])]:
                if not ids:
                    continue
                limits = (
                    periods[:1] if stop and len(ids) > max(map(len, pair)) else periods
                )
                for a, b in limits:
                    assert (a[ids].max(0) <= b[ids].min(0)).all()
        result.append(
            {
                "start": off,
                "costs": costs,
                "cliques": cliques,
                "code": code,
                "sensor": clocks,
            }
        )
    return result

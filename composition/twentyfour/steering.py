"""Incidence versus first choice on adjacent pairs and held-out host cores."""

from collections import Counter, defaultdict

from ..twentythree.compiler import library
from .common import get
from .compiler import blocks, compile_pair, features, menus, p, partial, price


def assess(groups):
    n = Counter()
    misses = []
    for key, rows in groups:
        bill = min(r[0] for r in rows)
        first = rows[0][0]
        n["menus"] += 1
        n["trials"] += len(rows)
        n["ties"] += sum(r[0] == bill for r in rows)
        n["first_regret"] += first - bill
        n["first_misses"] += first > bill
        hit = max(range(len(rows)), key=lambda i: rows[i][1:])
        v = rows[hit][0]
        n["regret"] += v - bill
        n["misses"] += v > bill
        n["wins"] += v < first
        n["worse"] += v > first
        if first > bill or v > bill:
            misses.append(
                [
                    key,
                    first,
                    hit,
                    v,
                    min(range(len(rows)), key=lambda i: rows[i][0]),
                    bill,
                ]
            )
    return dict(counts=n, misses=misses)


def run(times, inputs):
    # Score exact product intersections first and signed input reuse second.
    pair = defaultdict(list)
    locked = defaultdict(list)
    partials = defaultdict(list)
    for m, i, j, k, h, a, n, r, *_ in get("compiler", inputs)["records"]:
        row = [32 * n + r, h, a]
        pair[m].append(row)
        locked[m, i, j].append(row)
        partials[m, i, k].append(row)
    masks = sorted(pair)
    scores = {}
    for name, ids in [("early", masks[:4]), ("late", masks[4:])]:
        scores[name] = assess([(m, pair[m]) for m in ids])
        for kind, buckets in [("assigned", partials), ("locked", locked)]:
            scores[name + "/" + kind] = assess(
                (key, v) for key, v in buckets.items() if key[0] in ids
            )
    hosts, _ = library()
    lib = list(blocks())
    fixed = defaultdict(list)
    for m, axis, over, k, left, right in menus():
        # First adjacent pair in each union. Four overlap assignments and
        # three relative inner-coordinate orders. Sign index tied to order.
        if len(fixed[m]) >= 12:
            continue
        for r in range(3):
            i, j = left[0], right[9 * r]
            x, y = partial(i, lib[i][1], (m ^ over) | k), partial(j, lib[j][1], m ^ k)
            plan, z = compile_pair(x, y, m)
            fixed[m].append(
                (
                    axis,
                    [i, j, k],
                    z,
                    len(x.keys() & y.keys()),
                    len(features(x) & features(y)),
                )
            )
    results = defaultdict(list)
    rec = []
    for h, host in enumerate(hosts):
        for m, options in fixed.items():
            idx = next(p.indices(511 ^ m))
            core = p.targets(host, 1 << idx, [], [])[0]
            options0 = []
            for axis, loc, z, h0, a0 in options:
                plan, _ = compile_pair(core, z, m | 1 << idx)
                options0.append(
                    [
                        price(plan),
                        h0 + len(z.keys() & core.keys()),
                        a0 + len(features(z) & features(core)),
                    ]
                )
            key = axis + ("/held" if h >= len(hosts) * 2 // 3 else "/train")
            results[key].append(([h, m], options0))
            rec.append([h, m, idx, axis, options0])
            for r in range(3):
                results[key + "/locked"].append(([h, m, r], options0[r::3]))
    return dict(
        pairs=scores,
        hosts={k: assess(r) for k, r in results.items()},
        data=rec,
        menu={m: [loc for axis, loc, *_ in xs] for m, xs in fixed.items()},
    )

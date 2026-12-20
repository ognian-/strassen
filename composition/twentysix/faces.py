"""Common final corrections and cost of revising an issued first correction."""

import json
from collections import Counter
from time import perf_counter
from zlib import compress

from ..twentyfive import faces as old
from .common import get


def delta(first, last, right):
    if right:
        last = tuple(map(old.swap, last))
    changed = [a ^ (b & ((1 << 26) - 1)) for a, b in zip(first, last)]
    return (
        sum(x.bit_count() for x in changed),
        (changed[0] | changed[-1]).bit_count(),
        sum((x & ~a).bit_count() for x, a in zip(changed, first)),
    )


def choose(domains, constraints):
    # Arc consistency is a filter. Exhaust all residual choices when needed.
    stack = [domains]
    visits = 0
    while stack:
        d = stack.pop()
        visits += 1
        moved = True
        ok = True
        while moved and ok:
            moved = False
            for i, j, relation in constraints:
                a, b = d[i], d[j]
                u = v = 0
                for l in range(a.bit_length()):
                    if a >> l & 1 and (w := b & relation[l] & (1 << l if i == j else -1)):
                        u |= 1 << l
                        v |= w
                if not u:
                    ok = False
                    break
                if (a, b) != (u, v):
                    d[i] = u
                    d[j] = v
                    moved = True
        if not ok:
            continue
        point = next(
            (
                i
                for i, j, r in constraints
                if d[i].bit_count() > 1
                and any(d[i] >> l & 1 and d[j] & ~p for l, p in enumerate(r))
            ),
            None,
        )
        if point is None:
            v = [(a & -a).bit_length() - 1 for a in d]
            if any(not (r[v[i]] >> v[j] & 1) for i, j, r in constraints):
                raise ArithmeticError("CSP")
            return v, visits
        for bit in reversed(range(d[point].bit_length())):
            if d[point] >> bit & 1:
                child = d.copy()
                child[point] = 1 << bit
                stack.append(child)
    return None, visits


def optimize(domains, edges, lower, cap):
    checks = []
    for threshold in range(lower, cap + 1):
        active = []
        for i, j, table in edges:
            if all(max(v) <= threshold for v in table):
                continue
            active.append(
                (i, j, [sum(1 << l for l, x in enumerate(row) if x <= threshold) for row in table])
            )
        answer, count = choose([(1 << len(k)) - 1 for k in domains], active)
        checks.append([threshold, len(active), count])
        if answer:
            return dict(bound=threshold, assignment=answer, tests=checks)
    raise ArithmeticError("missing solution")


def cost_pair(i, j, ends, domains, metric):
    tables = [
        [[delta(a, b, d)[metric] for b in ends] for a in domains[t]] for d, t in enumerate((i, j))
    ]
    f, g = tables
    # Common endpoint, route-specific choices, fixed endpoint before ties,
    # and revision after seeing both supplied first choices.
    common = [[min(max(a, b) for a, b in zip(u, v)) for v in g] for u in f]
    separate = [[max(min(u), min(v)) for v in g] for u in f]
    lo = min(map(min, common))
    points = [max(min(a), min(b)) for a, b in zip(zip(*f), zip(*g))]
    if lo != min(points):
        raise ArithmeticError("exchange")
    robust = min(max(max(a), max(b)) for a, b in zip(zip(*f), zip(*g)))
    recourse = max(map(max, common))
    ties = sum(v == lo for v in points)
    return common, separate, [lo, min(map(min, separate)), recourse, robust, ties, points.index(lo)]


def experiment(panel, col, metric):
    def normalize(vs):
        return [(x,) for x in vs] if col == 3 else vs

    domains = [normalize(row[col]) for row in panel["types"][:166]]
    records = []
    edges = [[], []]
    fixed = [Counter() for _ in range(5)]
    counts = Counter()
    for rec in panel["answers"]:
        i, j, mass = rec[:3]
        if j == 166:
            continue
        common, route, row = cost_pair(i, j, normalize(rec[col]), domains, metric)
        records.append(row)
        counts[tuple(row[:4])] += 1
        for m, k in zip(fixed, row):
            m[k] += mass
        edges[0].append((i, j, common))
        edges[1].append((i, j, route))
    global_bound = [
        optimize(domains, x, max(v[k] for v in records), max(v[2] for v in records))
        for k, x in enumerate(edges)
    ]
    for k, out in enumerate(global_bound):
        answer = out["assignment"]
        witness = [table[answer[i]][answer[j]] for i, j, table in edges[k]]
        if max(witness) != out["bound"]:
            raise ArithmeticError("bound")
        out["worst"] = witness.index(out["bound"])
    return dict(
        column=col,
        metric=metric,
        profiles=[[*k, v] for k, v in sorted(counts.items())],
        mass=[sorted(x.items()) for x in fixed],
        global_bound=global_bound,
        records=compress(bytes(x for row in records for x in row), 9).hex(),
    )


def run(times, inputs):
    panel = get("faces")
    replay = old.run(times, inputs)
    if json.loads(json.dumps(replay)) != panel:
        raise ArithmeticError("XXV")
    if len(panel["answers"]) != 13988 or panel["types"][-1][3:] != [[], []]:
        raise ArithmeticError("types")
    started = perf_counter()
    results = [experiment(panel, col, k) for col, k in ((3, 0), (3, 2), (4, 0), (4, 1), (4, 2))]
    together = joint(panel, [v["global_bound"][0]["bound"] for v in results])
    exact = joint(panel, [18, 8, 30, 21, 15])
    if exact["answer"]["bound"] != 0:
        raise ArithmeticError("simultaneous")
    times["optimization"] = perf_counter() - started
    return dict(
        checked=panel["checked"],
        unavailable=panel["types"][-1],
        even_pairs=sum(row[1] == 166 for row in panel["answers"]),
        results=results,
        joint=together,
        simultaneous=exact,
    )


def joint(panel, limits):
    """Can one compatible 16-level map attain every separate bound?"""
    domains = [row[4] for row in panel["types"][:166]]
    edges = []
    tables = []
    for i, j, mass, raw, ends in panel["answers"]:
        if j == 166:
            continue

        def over(x, y, d):
            cost = delta(x[:1], y[:1], d)[::2] + delta(x, y, d)
            return max([0] + [v - k for v, k in zip(cost, limits)])

        left, right = [
            [[over(x, y, d) for y in ends] for x in domains[v]] for d, v in enumerate((i, j))
        ]
        common = [[min(max(a, b) for a, b in zip(u, v)) for v in right] for u in left]
        tables.append((left, right))
        edges.append((i, j, common))
    missing = [[i, j] for i, j, g in edges if min(map(min, g))]
    lower = max(min(map(min, g)) for i, j, g in edges)
    answer = optimize(domains, edges, lower, 32)
    choice = answer["assignment"]
    bound = answer["bound"]
    examples = []
    for (i, j, g), (f, h) in zip(edges, tables):
        a, b = f[choice[i]], h[choice[j]]
        examples.append(next(k for k, (x, y) in enumerate(zip(a, b)) if max(x, y) <= bound))
    return dict(
        limits=limits,
        missing=missing,
        lower=lower,
        answer=answer,
        targets=compress(bytes(examples), 9).hex(),
    )

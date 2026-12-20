"""Exact endpoint choices over the seven nonempty charts of an odd triple."""

from collections import Counter
from functools import lru_cache
from itertools import chain, permutations, product
from time import perf_counter
from zlib import decompress

from ..twentyfive import faces as old
from ..twentysix import faces as pairs
from .common import XXV, get


def codes(labels, cols, base, rhs, solve):
    allcols = base + [cols[i] for i in labels]

    @lru_cache(None)
    def layer(target):
        out = []
        for mask in range(1 << len(labels)):
            t = target
            for i in old.positions(mask):
                t ^= allcols[25 + i][0]
            out.extend(x | (mask << 25) for x in solve(t))
        best = min(x.bit_count() for x in out)
        return sorted(x for x in out if x.bit_count() == best)

    first = layer(rhs[0])
    lifts = []
    for x in first:
        r = rhs
        for i in old.positions(x):
            r = old.plus(r, allcols[i])
        assert r[0] == 0
        lifts.extend([x, y] for y in layer(r[1]))
    floor = min(y.bit_count() for x, y in lifts)
    return [first, [z for z in lifts if z[1].bit_count() == floor]]


def build(panel, triples):
    _, loops, _, _, orders, original, _ = old.old.blank()
    orders = list(chain.from_iterable(orders))[: len(original)]
    n = 14
    assert loops[n][1] == 4261015
    rows = [v[:n] + v[n + 1 :] for v in original]
    base = list(map(old.planes, zip(*rows)))
    t = panel["mark"]
    vals = [sum(a * b for a, b in zip(r, t)) for r in rows]
    assert all(x % 4 == 0 for x in vals)
    rhs = old.planes([x // 4 for x in vals])
    solve, k, s = old.solver(base)
    assert (k, s) == (panel["rank"], panel["kernel"]) and not solve(rhs[0])
    actual = [old.old.column(row[0], orders) for row in panel["types"][:166]]
    cols = list(map(old.planes, actual))
    even = old.planes(tuple(r[n] for r in original))
    assert old.codes(even, (0, 0), base, rhs, solve) == ((), ())
    domains = {(i,): r[3:] for i, r in enumerate(panel["types"][:166])}
    domains.update({(i, j): [a, b] for i, j, _, a, b in panel["answers"] if j < 166})
    for i in domains:
        assert codes(i, cols, base, rhs, solve) == domains[i]
    checked = [0, 0]
    for key in triples:
        first, lifts = codes(key, cols, base, rhs, solve)
        domains[key] = [first, lifts]
        for j, (scale, opts) in enumerate(((8, [(x, 0) for x in first]), (16, lifts))):
            for x, y in opts:
                corr = [(i, 4) for i in old.positions(x)] + [
                    (i, 8) for i in old.positions(y)
                ]
                for h, (r, v) in enumerate(zip(rows, vals)):
                    assert (
                        v
                        + sum(
                            f * (r[i] if i < 25 else actual[key[i - 25]][h])
                            for i, f in corr
                        )
                    ) % scale == 0
                checked[j] += 1
    return domains, checked


def revision(a, b, hit):
    # b has an extra named column in position hit
    bit = 1 << (25 + hit)
    change = [x ^ ((y & (bit - 1)) | ((y >> 1) & -bit)) for x, y in zip(a, b)]
    return (
        change[0].bit_count(),
        (change[0] & ~a[0]).bit_count(),
        sum(x.bit_count() for x in change),
        (change[0] | change[-1]).bit_count(),
        sum((x & ~v).bit_count() for x, v in zip(change, a)),
    )


def feasible(sizes, tables, cap, fixed):
    # Each table is on the three vertices of a route, sharing all six
    # pair occurrences with other routes of the same or another triple.
    domains = {i: (1 << n) - 1 for i, n in sizes.items()}
    for k, j in fixed.items():
        if k in domains:
            domains[k] = 1 << j
    tests = []
    for keys, rows in tables:
        good = [v for z, v in rows if z <= cap]
        if not good:
            return None, 0
        if len(good) < len(rows):
            tests.append((keys, good))
    search = [domains]
    tries = 0
    while search:
        d = search.pop()
        tries += 1
        while True:
            changed = False
            bad = None
            for (a, b, c), rows in tests:
                u = v = w = 0
                A, B, C = d[a], d[b], d[c]
                ok = False
                for x, y, z in rows:
                    if x & A and y & B and z & C:
                        u |= x
                        v |= y
                        w |= z
                        if x == A & -A and y == B & -B and z == C & -C:
                            ok = True
                if not u:
                    break
                if (A, B, C) != (u, v, w):
                    changed = True
                    d[a], d[b], d[c] = u, v, w
                if not ok:
                    bad = (a, b, c)
            else:
                if changed:
                    continue
                if bad is None:
                    return {k: (q & -q).bit_length() - 1 for k, q in d.items()}, tries
                point = min(
                    (k for k in bad if d[k].bit_count() > 1),
                    key=lambda k: (len(k), d[k].bit_count()),
                )
                for i in reversed(list(old.positions(d[point]))):
                    search.append(d | {point: 1 << i})
                break
            break
    return None, tries


def solve(sizes, tables, fixed, lower=None):
    if lower is None:
        lower = max(min(v for v, z in rows) for keys, rows in tables)
    bounds = sorted({x for _, rows in tables for x, y in rows if x >= lower})
    lo, hi = -1, len(bounds) - 1
    history = []
    best = None
    while hi > lo + 1:
        m = (lo + hi) // 2
        ans, tries = feasible(sizes, tables, bounds[m], fixed)
        history.append([bounds[m], tries, int(ans is not None)])
        if ans is not None:
            hi = m
            best = ans
        else:
            lo = m
    if best is None:
        best, tries = feasible(sizes, tables, bounds[hi], fixed)
        history.append([bounds[hi], tries, int(best is not None)])
    assert best is not None
    worst = []
    for i, (keys, rows) in enumerate(tables):
        sol = tuple(1 << best[k] for k in keys)
        price = next(v for v, z in rows if sol == z)
        assert price <= bounds[hi]
        if price == bounds[hi]:
            worst.append(i)
    assert worst
    return dict(
        bound=bounds[hi],
        assignment=[best[k] for k in sorted(best)],
        tests=history,
        worst=worst[:12],
        active=len(worst),
    )


def experiment(triples, domains, previous, task):
    mode = task == "eight"
    reduced = {
        k: ([(x,) for x in vals[0]] if mode else vals[1]) for k, vals in domains.items()
    }
    baseline = {"eight": 17, "sixteen": 30, "joint": 0}[task]
    limits = previous["simultaneous"]["limits"]

    def edge(x):
        if task == "joint":
            return max([0] + [v - limit for v, limit in zip(x, limits)])
        return x[0 if mode else 2]

    def route(keys):
        a, b, c = keys
        first = next(i for i, v in enumerate(b) if v not in a)
        last = next(i for i, v in enumerate(c) if v not in b)
        ed = []
        cum = []
        added = []
        cum_bound = []
        for i, j, k in product(*(range(len(reduced[x])) for x in keys)):
            x = revision(reduced[a][i], reduced[b][j], first)
            y = revision(reduced[b][j], reduced[c][k], last)

            def value(total):
                if task == "joint":
                    return max(
                        [0]
                        + [
                            (u + v if total else max(u, v)) - limit * (1 + total)
                            for u, v, limit in zip(
                                x, y, previous["simultaneous"]["limits"]
                            )
                        ]
                    )
                h = 0 if mode else 2
                return x[h] + y[h] if total else max(x[h], y[h])

            bits = 1 << i, 1 << j, 1 << k
            ed.append((value(False), bits))
            cum.append((value(True), bits))
            added.append((edge(y), bits))
            cum_bound.append((value(True) if edge(x) <= baseline else 1000, bits))
        return [(keys, ed), (keys, cum), (keys, added), (keys, cum_bound)]

    solution = previous["simultaneous"]
    single = solution["answer"]["assignment"]
    pair = list(decompress(bytes.fromhex(solution["targets"])))
    ids = [k for k in domains if len(k) == 2]
    fixed = {(i,): j for i, j in enumerate(single)} | dict(zip(ids, pair, strict=True))
    if mode:
        fixed = {
            k: domains[k][0].index(reduced0[j][0])
            for k, j in fixed.items()
            for reduced0 in [domains[k][1]]
        }
    tables = [[], [], [], []]
    sizes = {}
    local = []
    for c in triples:
        routes = [
            route(((i,), tuple(sorted((i, j))), c)) for i, j, k in permutations(c)
        ]
        dims = {k: len(reduced[k]) for r in routes for k in r[0][0]}
        sizes.update(dims)
        row = []
        for h in range(4):
            subset = [r[h] for r in routes]
            tables[h] += subset
            if h < 3:
                row += [
                    solve(dims, subset, {})["bound"],
                    solve(dims, subset, {k: fixed[k] for k in dims if k in fixed})[
                        "bound"
                    ],
                ]
        local.append(row)
    best = []
    for h in range(3):
        for j in range(2):
            best.append(
                solve(
                    sizes,
                    tables[h],
                    fixed if j else {},
                    max(x[2 * h + j] for x in local),
                )
            )
    # Keep every untouched XXVI pair extendible at its old optimum.
    # Eliminate that pair's private endpoint existentially. Repeat the
    # left singleton as a third variable to use the same relation engine.
    others = []
    for a, b in ids:
        if (a, b) in sizes:
            continue
        x, y = ((a,), (b,))
        rows = []
        for i, u in enumerate(reduced[x]):
            for j, v in enumerate(reduced[y]):
                if a == b and i != j:
                    continue
                bill = min(
                    max(edge(revision(u, p, 1)), edge(revision(v, p, 0)))
                    for p in reduced[a, b]
                )
                rows.append((0 if bill <= baseline else 1000, (1 << i, 1 << j, 1 << i)))
        if any(z for z, v in rows):
            others.append(((x, y, x), rows))
    assert all((i,) in sizes for i in range(166))
    full = solve(sizes, tables[0] + others, {})
    full_cumulative = solve(sizes, tables[3] + others, {})
    assert max(full["bound"], full_cumulative["bound"]) < 1000
    return dict(
        records=local,
        profiles=sorted(Counter(map(tuple, local)).items()),
        global_bounds=best,
        other_constraints=len(others),
        extended=[full, full_cumulative],
    )


def run(times, inputs):
    panel = get("faces", XXV)
    previous = get("faces")
    t = perf_counter()
    for k in ("joint", "simultaneous"):
        assert pairs.joint(panel, previous[k]["limits"]) == previous[k]
    assert (
        previous["joint"]["limits"][0] == 17
        and previous["simultaneous"]["limits"][0] == 18
    )
    lines = previous["joint"]["missing"]
    triples = sorted(
        {
            tuple(sorted((i, j, k)))
            for i, j in lines
            for k in range(166)
            if k not in (i, j)
        }
    )
    domains, checked = build(panel, triples)
    times["frames"] = perf_counter() - t
    out = dict(
        previous=[lines, previous["simultaneous"]["limits"]],
        checked=checked,
        triples=[[k, *domains[k]] for k in triples],
    )
    for task in ("eight", "sixteen", "joint"):
        t = perf_counter()
        out[task] = experiment(triples, domains, previous, task)
        times[task] = perf_counter() - t
    return out

"""Independent probes for the Campaign XXXIII geometry assessment."""

from collections import Counter
from functools import cache
from itertools import combinations
import json
from pathlib import Path
import sys


def schedules():
    from .thirtytwo.peak import prev, earlier, c, alternatives, reverse

    cells = c.get("compiler", c.XXV)["records"]
    lib = list(c.blocks())
    trials = earlier("boundary")["winners"]
    for k, pos, mult, peak, j, f, r in prev("schedules")["rows"]:
        if peak == 18:
            rows, inv, b, _, _ = trials[k]
            base, slots = c.make(lib, cells[pos])
            choices = list(
                alternatives(tuple(map(tuple, rows)), tuple(map(tuple, inv)), b)
            )
            (_, cut, *_), plan = reverse(base, slots, choices[j], f)
            yield (k, pos, j, f, r), cut, plan


def links(cut, plan, cap=17, route=()):
    # At a completed ideal, a unit move adds one currently ready operation.
    # Work with native wire labels. Bit 0 keeps final outputs live.
    deps = {j: {abs(x), abs(y)} for j, (_, x, y) in enumerate(plan["ops"], 19)}
    ins = set(range(1, 19))
    users = {
        i: sum(1 << j for j in deps if i in deps[j])
        | int(i in set(map(abs, plan["outputs"])))
        for i in ins | deps.keys()
    }
    assert all(users[i] for i in deps)

    def mask(s):
        return sum(1 << j for j in s)

    needs = {i: mask(d) for i, d in deps.items()}
    allops = mask(deps)
    first = (1 << (cut + 1)) - 1

    def live(s):
        left = allops ^ mask(s)
        return sum(bool(users[j] & (left | 1)) for j in ins.union(s))

    @cache
    def complete(left, load):
        # A ready move freeing at least one operand can always be moved to
        # the front. Until its old position, one freed wire pays for its result.
        if not left:
            return ()
        pool = left & first or left
        rising = []
        while pool:
            bit = pool & -pool
            pool -= bit
            i = bit.bit_length() - 1
            if left & needs[i]:
                continue
            rest = left ^ bit
            retired = sum(not users[j] & (rest | 1) for j in deps[i])
            if retired:
                path = complete(rest, load + 1 - retired)
                return None if path is None else (i, *path)
            if load < cap:
                rising.append(i)
        for i in rising:
            path = complete(left ^ (1 << i), load + 1)
            if path is not None:
                return (i, *path)
        return None

    def finish(s):
        if live(s) > cap:
            return None
        return complete(allops ^ mask(s), live(s))

    counts = Counter()
    saved = None
    local = None
    done = set()
    for depth in range(len(route) + 1):
        if depth:
            j = route[depth - 1]
            assert j not in done and deps[j] <= ins | done
            assert j <= cut or all(i in done for i in deps if i <= cut)
            done.add(j)
            assert live(done) <= cap
        ready = sorted(
            j
            for j in deps
            if j not in done
            and deps[j] <= ins | done
            and (j <= cut or all(i in done for i in deps if i <= cut))
        )
        if len(ready) < 3:
            continue
        singles = [j for j in ready if live(done | {j}) <= cap]
        squares = {
            s: finish(done.union(s))
            for s in combinations(singles, 2)
            if live(done.union(s)) <= cap
        }
        # These are outgoing links only. Every k-subset must be legal and extend.
        edges = {s for s, tail in squares.items() if tail is not None}
        vertices = sorted({i for s in edges for i in s})
        feasible = edges
        for size in range(3, len(vertices) + 1):
            if len(feasible) < size:
                break
            larger = set()
            for group in combinations(vertices, size):
                faces = list(combinations(group, size - 1))
                if not all(face in feasible for face in faces):
                    continue
                counts[f"full_boundary_{size}"] += 1
                state = done.union(group)
                tail = finish(state)
                if tail is not None:
                    larger.add(group)
                else:
                    counts[f"missing_{size}"] += 1
                    if saved is None:
                        saved = dict(
                            prefix=route[:depth],
                            group=group,
                            live=live(state),
                            paths=[
                                tuple(route[:depth]) + face + finish(done.union(face))
                                for face in faces
                            ],
                        )
            feasible = larger
        for tri in combinations(singles, 3):
            pairs = list(combinations(tri, 2))
            if not all(s in squares for s in pairs):
                continue
            counts["pairwise_cap"] += 1
            above = live(done.union(tri)) > cap
            counts["local_missing"] += int(above)
            if above and local is None:
                local = dict(
                    prefix=route[:depth],
                    tri=tri,
                    loads=[
                        [live(done.union(s)) for s in combinations(tri, r)]
                        for r in range(4)
                    ],
                )
    assert not route or done == set(deps)
    complete.cache_clear()
    return counts, saved, local


def sweep(deeper):
    nums = Counter()
    plans = Counter()
    sample = None
    n = 0
    raw = json.loads(
        (
            Path(__file__).resolve().parents[1] / "artifacts/campaign32/peak.json"
        ).read_text()
    )
    first_local = None
    for (label, cut, plan), (k, pos, cap, _, path) in zip(
        schedules(), raw, strict=True
    ):
        assert (k, pos, cap) == (*label[:2], 17)
        counts, ex, local = links(cut, plan, route=path if deeper else ())
        if local and first_local is None:
            first_local = dict(schedule=label, **local)
        nums.update(counts)
        plans.update(k for k in counts if counts[k])
        if ex is not None and not sample:
            sample = dict(schedule=label, **ex)
        n += 1
    assert n == 144
    return dict(
        n_schedules=n, totals=nums, plans=plans, witness=sample, local=first_local
    )


def peak():
    return sweep(False)


def deeper():
    return sweep(True)


def search():
    from . import planar_pilot as p
    from .retention_pilot import distances
    from .twentyeight.probes import trace

    def mul(left, right):
        a, b, c, d = left
        e, f, g, h = right
        return (a * e + b * g, a * f + b * h, c * e + d * g, c * f + d * h)

    def orbit(word):
        m = (1, 0, 0, 1)
        for letter in word:
            m = mul(m, (34, 21, 21, 13) if letter in "(g" else (97, -231, 21, -50))
        a, b, c, d = m
        assert a * d - b * c == 1
        return m

    def cosh2(left, right):
        a, b, c, d = left
        return sum(x * x for x in mul((d, -b, -c, a), right))

    def splits(tree, start=0):
        if not tree:
            return set(), start + 1
        left, mid = splits(tree[0], start)
        right, end = splits(tree[1], mid)
        return left | right | {(start, end)}, end

    def rounded(x, step):
        return (x + step - 1) // step if step else 0

    witnesses = [orbit(w) for w in ("ggghh", "gghgh")]
    traces = [m[0] + m[3] for m in witnesses]
    assert list(map(abs, traces)) == [183060817, 146001035]
    points = [orbit(p.dyck(t)) for t in p.trees(6)]
    clades = [splits(t)[0] for t in p.trees(6)]
    rows = p.loop_rows(6)
    n = len(rows)
    out = {}
    for name, pairs in p.edges(6).items():
        graph = [[] for _ in rows]
        for i, j in sorted(pairs):
            graph[i].append(j)
            graph[j].append(i)
        bounds = [max(abs(col[i] - col[j]) for i, j in pairs) for col in zip(*rows)]
        L = max(cosh2(points[i], points[j]) for i, j in pairs)
        levels = [2, L]

        def hyper(i, j):
            x = cosh2(points[i], points[j])
            while levels[-1] < x:
                levels.append(L * levels[-1] - levels[-2])
            return next(k for k, t in enumerate(levels) if t >= x)

        S = max(len(clades[i] - clades[j]) for i, j in pairs)
        result = Counter()
        for g, target in enumerate(rows):
            exact = distances(graph, g)
            old = [
                max(rounded(abs(a - b), d) for a, b, d in zip(row, target, bounds))
                for row in rows
            ]
            hyp = [hyper(i, g) for i in range(n)]
            tree = [rounded(len(s - clades[g]), S) for s in clades]
            scores = dict(
                loops=old,
                hyper=hyp,
                loops_hyper=list(map(max, old, hyp)),
                clades=tree,
                loops_clades=list(map(max, old, tree)),
            )
            for h in scores.values():
                assert h[g] == 0 and all(abs(h[i] - h[j]) <= 1 for i, j in pairs)
            for s, cost in exact.items():
                if s == g:
                    continue
                result["tasks"] += 1
                result["hyper_gt_loops"] += hyp[s] > old[s]
                result["clades_gt_loops"] += tree[s] > old[s]
                result["hyper_h" + str(hyp[s])] += 1
                for sign, queue in [(1, "forward"), (-1, "reverse")]:
                    for method, h in scores.items():
                        length, visits, pred = trace(s, g, graph, h, sign)
                        assert cost == length
                        if method == "loops":
                            control = pred
                        else:
                            assert pred == control
                        result[queue + "_" + method] += len(visits)
        out[name] = dict(max_changed_clades=S, max_twice_cosh_edge=L, **result)
    assert sum(v["tasks"] for v in out.values()) == 36802
    assert sum(v["forward_loops"] for v in out.values()) == 1469015
    return dict(traces=traces, graphs=out)


def smooth():
    from .piecewise_rdic_pilot import solver
    from .twentynine.rdic import engine, reach

    rows, probes, opt = engine()
    keys = reach(rows, probes)

    def offers(k):
        for x, c, u, v, ts in probes(k):
            yield x, c, u, v, *ts

    menu, path, suffixes = solver(offers, opt, keys)

    @cache
    def coords(k, r, x, y, a):
        f, u, v = menu(k, r)[x]
        m = u if a else v
        g = menu(m, r - a)[y & m[0]][0]
        return 4**f.need + 4 ** (f.spent + g.need), 4 ** (f.spent + g.spent)

    @cache
    def check(f, g, p, q, zs):
        for (A, B), t in ((p, f), (q, g)):
            assert B == 4**t.spent and 4**t.need <= A < 4 ** (t.need + 1)
            assert ((A.bit_length() - 1) // 2 - t.spent) == t.need - t.spent
        deltas = [f.at(z) - g.at(z) for z in zs]
        assert min(deltas) == min(deltas[0], deltas[-1])
        assert max(deltas) == max(deltas[0], deltas[-1])
        assert max(map(abs, deltas)) <= max(
            abs(f.need - g.need), abs(f.spent - g.spent)
        )
        if f.need == g.need and f.spent != g.spent:
            assert (p[1] * q[0] - p[0] * q[1]) * (f.spent - g.spent) > 0
        return dict(
            route_pairs=1,
            comparisons=len(zs),
            endpoint_evaluations=min(len(zs), 2),
            profiles_equal=int(f == g),
            profile_equal_raw_distinct=int(f == g and p != q),
            profile_distinct_equal_on_Z=int(f != g and not any(deltas)),
            equal_on_Z=int(not any(deltas)),
            equal_low_only=int(deltas[0] == 0 and deltas[-1] != 0),
            equal_high_only=int(deltas[0] != 0 and deltas[-1] == 0),
            same_spend_different_entry=int(f.spent == g.spent and f.need != g.need),
        )

    counts = Counter()
    for (k, i), bits in keys.items():
        for r, bs in enumerate(bits):
            if not bs:
                continue
            limit = bs.bit_length() - 1
            first = sorted(x for x, (f, _, _) in menu(k, r).items() if f.need <= limit)
            for x, y in combinations(first, 2):
                for a, b in [(0, 0), (1, 0), (0, 1), (1, 1)]:
                    if a + b > r:
                        continue
                    u = path(k, r, x, y, a, b)
                    if not u or u[0].need > limit:
                        continue
                    v = path(k, r, y, x, b, a)
                    if not v or v[0].need > limit:
                        continue
                    (f, m), (g, n) = u, v
                    assert m == n
                    zs = tuple(
                        sorted(
                            z
                            for z in suffixes(m, r - a - b)
                            if z <= limit - min(f.spent, g.spent)
                        )
                    )
                    assert zs and zs[0] == opt(m, r - a - b)[0]
                    counts.update(
                        check(f, g, coords(k, r, x, y, a), coords(k, r, y, x, b), zs)
                    )
    assert counts["route_pairs"] == 234352 and counts["comparisons"] == 1182480
    return counts


def pascal():
    # Integrate the hyperbolic area over [1/2, 3/2]^2. The inner integral
    # is elementary and monotone in the outer variable. Checks are numerical.
    from math import sqrt, asinh, fsum

    def inner(x):
        return (asinh(sqrt(1.5 / (1 + x))) - asinh(sqrt(0.5 / (1 + x)))) / (2 * sqrt(x))

    def estimates(n):
        total = fsum(inner(0.5 + i / n) for i in range(1, n))
        return [
            (total + inner(1.5)) / n,
            fsum(inner(0.5 + (i + 0.5) / n) for i in range(n)) / n,
            (total + inner(0.5)) / n,
        ]

    coarse, fine = estimates(4096), estimates(65536)
    assert coarse[0] < fine[0] < fine[1] < fine[2] < coarse[2]
    return dict(right_midpoint_left_4096=coarse, right_midpoint_left_65536=fine)


if __name__ == "__main__":
    functions = dict(
        peak=peak, deeper=deeper, search=search, smooth=smooth, pascal=pascal
    )
    names = sys.argv[1:] or list(functions)
    print(json.dumps({name: functions[name]() for name in names}, indent=2))

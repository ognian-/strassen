"""Stateful peak occupancy of Walsh and planner runs, plus signed plane execution."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from itertools import product
from time import perf_counter

from ..twentythree import eml as prior
from ..twentytwo.eml import apply, builder, exhibit


def profile(g, roots, width, changed, carry, order=None):
    """Fixed gate order. Numeric input slots can be resident or arrive on first use."""
    height = len(roots)
    support = 0
    for v in roots:
        support |= g.support[v]
    active = [i for i in range(len(g.nodes)) if support >> i & 1]
    if order is not None:
        assert sorted(order) == active
        active = order
    numeric = {
        int(args[0]): i
        for i, (op, *args) in enumerate(g.nodes)
        if op == "load" and isinstance(args[0], str)
    }
    if carry:
        assert len(numeric) == height + 2 * changed
        new = {numeric[j] for j in range(height + changed, height + 2 * changed)}
        outside = width - changed
        retained = new | set(roots)
    else:
        assert len(numeric) == width
        new = set()
        outside = 0
        retained = set(numeric.values()) | set(roots)
    start = {i: 0 for i in numeric.values()}
    end = {i: 0 for i in numeric.values()}
    first = {}
    for t, i in enumerate(active, 1):
        op, *args = g.nodes[i]
        if i not in start:
            start[i] = t
        if op != "load":
            for j in args:
                assert j < i
                first.setdefault(j, t)
                end[j] = t
    for i in retained:
        end[i] = len(active) + 1
    assert start.keys() == end.keys() and new <= first.keys()
    result = {}
    for name in ("batch", "stream"):
        s = start.copy()
        if name == "stream":
            for i in new:
                s[i] = first[i]
        plus, minus = defaultdict(list), defaultdict(list)
        count = Counter()
        for i, t in s.items():
            assert t <= end[i]
            plus[t].append(i)
            minus[end[i]].append(i)
            count[t] += 1
            count[end[i] + 1] -= 1
        high = 0
        live = set()
        now = outside
        trace = []
        for t in range(len(active) + 2):
            assert not live.intersection(plus[t])
            live.update(plus[t])
            now += count[t]
            assert now == outside + len(live)
            if now > high:
                trace.append([t, now])
            high = max(now, high)
            if t and t <= len(active):
                i = active[t - 1]
                op, *args = g.nodes[i]
                if op != "load":
                    assert i in live and all(j in live for j in args)
            if t == len(active) + 1:
                assert live == retained
            for i in minus[t]:
                live.remove(i)
        assert not live
        result[name] = [high, trace]
    assert result["batch"][0] >= result["stream"][0]
    return result


def metrics(program, width, changed=0, carry=False):
    g, r, prior_stats = program
    lower, mapping = g.lower()
    out = {}
    for label, graph, roots in (("source", g, r), ("eml", lower, [mapping[j] for j in r])):
        z = graph.measure(roots)
        assert z["shared"] == prior_stats[label]["shared"]
        occupancy = profile(graph, roots, width, changed, carry)
        out[label] = dict(
            gates=z["shared"],
            loads=z["loads"],
            ops=z["ops"],
            legacy=prior_stats[label]["live"],
            batch=occupancy["batch"][0],
            stream=occupancy["stream"][0],
            trace=occupancy,
        )
    return out


def reorder(program):
    """Depth-first schedules on the same DAG, preserving every shared node."""
    g, roots, _ = program
    h, lookup = g.lower()
    result = []
    for reverse in (False, True):
        for mode in ("left", "right", "deep"):
            trials = []
            for graph, r in ((g, roots), (h, [lookup[i] for i in roots])):
                order = []
                seen = set()

                def visit(i):
                    if i in seen:
                        return
                    seen.add(i)
                    op, *args = graph.nodes[i]
                    if op != "load":
                        if mode == "right":
                            args.reverse()
                        elif mode == "deep":
                            args.sort(key=lambda j: -graph.depth[j])
                        for k in args:
                            visit(k)
                    order.append(i)

                for i in r[::-1] if reverse else r:
                    visit(i)
                trials.append(profile(graph, r, 16, 0, False, order)["batch"][0])
            result.append([reverse, mode, *trials])
    return result


def optimize(fresh, patches):
    """Each step returns exactly the same state. Keep every observed cap boundary."""
    results = []
    for load in ("batch", "stream"):
        for cost in ("source", "eml"):
            for combined in (False, True):
                phases = ("source", "eml") if combined else (cost,)

                def top(x):
                    return max(x[z][load] for z in phases)

                peaks = sorted({top(x) for x in [fresh, *patches]})
                table = []
                for cap in sorted(set(peaks + [peaks[0] - 1])):
                    if top(fresh) > cap:
                        table.append([cap, None, []])
                        continue
                    p = fresh[cost]["gates"]
                    restart = [0]
                    steps = [fresh]
                    for i, x in enumerate(patches, 1):
                        if top(x) > cap or x[cost]["gates"] >= p:
                            restart.append(i)
                            steps.append(fresh)
                        else:
                            steps.append(x)
                    assert max(top(x) for x in steps) <= cap
                    table.append(
                        [
                            cap,
                            [sum(x[z]["gates"] for x in steps) for z in ("source", "eml")],
                            restart,
                        ]
                    )
                results.append(dict(load=load, cost=cost, combined=combined, table=table))
    return results


@cache
def sweep_row(e):
    columns, rows, expected = prior.walsh_data()
    p = prior.patch(columns, e)
    a = rows[0]
    b = a.copy()
    for j in e:
        b[j] += len(e) * (-1) ** j
    values = expected[0] + [v[j] for v in (a, b) for j in e]
    assert apply(p, values) == [sum(x * w[i] for x, w in zip(b, columns)) for i in range(16)]
    return metrics(p, 16, len(e), True)


def stream(columns, rows, expected, fresh, sweep):
    width = len(columns)
    height = len(columns[0])
    edits = [tuple(j for j in range(width) if x[j] != y[j]) for x, y in zip(rows, rows[1:])]
    assert all(apply(fresh, x) == y for x, y in zip(rows, expected))
    for j, w in enumerate(columns):
        assert apply(fresh, [int(i == j) for i in range(width)]) == list(w)
    variants = {}
    for i, changes in enumerate(edits):
        p = prior.patch(columns, changes)
        values = expected[i] + [rows[t][j] for t in (i, i + 1) for j in changes]
        assert apply(p, values) == expected[i + 1]
        if changes not in variants:
            variants[changes] = metrics(p, width, len(changes), True)
    base = metrics(fresh, width)
    policies = optimize(base, [variants[e] for e in edits])
    widths = []
    if sweep:
        for size in range(1, 17):
            e = tuple((3 * (size - 1) + j) % 16 for j in range(size))
            row = sweep_row(e)
            runs = []
            for start in range(16):
                group = tuple((start + j) % 16 for j in range(size))
                v = sweep_row(group)
                assert group not in variants or v == variants[group]
                runs.append(
                    [[v[z][key] for key in ("gates", "stream", "batch")] for z in ("source", "eml")]
                )
            widths.append([size, e, row, runs])
    return dict(
        width=width,
        height=height,
        fresh=base,
        edits=edits,
        changes=[[e, h] for e, h in variants.items()],
        policies=policies,
        widths=widths,
    )


def planes(v):
    out = {}
    for j, a in enumerate(map(Fraction, v)):
        d = a.denominator.bit_length() - 1
        assert 1 << d == a.denominator
        for t in range(abs(a.numerator).bit_length()):
            if (abs(a.numerator) >> t) & 1:
                out.setdefault(t - d, [0] * len(v))[j] = 1 if a > 0 else -1
    result = {i: tuple(row) for i, row in sorted(out.items())}
    assert [sum(Fraction(2) ** k * r[j] for k, r in result.items()) for j in range(len(v))] == list(
        v
    )
    return result


def dot(terms):
    return [sum(c * a[i] * b[j] for c, a, b in terms) for i, j in product(range(2), repeat=2)]


def compile_terms(terms):
    g, x = builder(2)
    ys = [[] for i in x]
    for c, a, b in terms:
        s = prior.reduce_row(
            [v if w == 1 else 0 - v if w == -1 else w * v for v, w in zip(x, b) if w]
        )
        if c != 1:
            s = s * c
        for i, u in enumerate(a):
            if u:
                ys[i].append(s if u == 1 else 0 - s if u == -1 else u * s)
    p = exhibit(g, [prior.reduce_row(row) if row else g.load(0) for row in ys])
    target = dot(terms)
    assert all(apply(p, [int(j == h) for j in range(2)]) == target[h::2] for h in range(2))
    return dict(terms=len(terms), matrix=list(map(str, target)), stats=metrics(p, 2))


def signed(b):
    a = (2, 3)
    target = dot([(1, a, b)])
    changed = (b[0] + 8, b[1] - Fraction(1, 64))
    labels = [
        (a, (Fraction(changed[0], 2) + h, Fraction(changed[1], 2) - h))
        for h in (Fraction(1, 4), Fraction(-1, 4))
    ]
    maps = [(1, u, v) for u, v in labels]
    P = dot(maps)
    Z = [-2, 0, -3, 0]
    L = [x - y - 8 * z for x, y, z in zip(target, P, Z)]
    assert max(map(abs, L)) <= Fraction(1, 8)
    raw = []
    seeds = []
    heights = []
    for i, (u, v) in enumerate(labels):
        U, V = planes(u), planes(v)
        heights.extend(abs(j) for j in (*U, *V))
        for (f, left_factor), (g, r) in product(U.items(), V.items()):
            seeds.append([i, f, g, left_factor, r])
            raw.append((Fraction(2) ** (f + g), left_factor, r))
        start = [x for x in seeds if x[0] == i]
        restored = []
        for slot in (1, 2):
            factors = sorted(set((s[slot], s[slot + 2]) for s in start))
            restored.append(
                tuple(sum(Fraction(2) ** e * w[j] for e, w in factors) for j in range(2))
            )
        assert restored == [u, v]
    assert len(raw) <= len(labels) * (2 * max(heights) + 1) ** 2
    merged = Counter()
    for c, left_factor, r in raw:
        i = next(x for x in left_factor if x)
        j = next(x for x in r if x)
        merged[tuple(i * x for x in left_factor), tuple(j * x for x in r)] += i * j * c
    small = [(v, left_factor, r) for (left_factor, r), v in merged.items() if v]
    assert dot(raw) == dot(small) == P
    groups = [[], [], []]
    for c, left_factor, r in raw:
        q = c / 8
        groups[0 if q >= 1 else 1 if q >= Fraction(1, 256) else 2].append((q, left_factor, r))
    high, middle, low = map(dot, groups)
    assert all(x.denominator == 1 for x in high)
    assert all(
        Fraction(x, 8) - m == z + h + t + residual / 8
        for x, m, z, h, t, residual in zip(target, middle, Z, high, low, L)
    )
    return dict(
        b=b,
        power=1,
        c=3,
        unit_labels=len(labels),
        height=max(heights),
        target=target,
        seeds=seeds,
        Z=Z,
        L=list(map(str, L)),
        integer=list(map(str, high)),
        tail=list(map(str, low)),
        counts=list(map(len, groups)),
        programs={
            name: compile_terms(v)
            for name, v in (
                ("maps", maps),
                ("planes", raw),
                ("merged", small),
                ("discounts", groups[1]),
            )
        },
    )


def partition_menu():
    """Direct Walsh, structural sharing within contiguous output blocks only."""
    columns, rows, expected = prior.walsh_data()
    menus = {}
    for i in range(16):
        for j in range(i + 1, 17):
            g, x = builder(16)
            out = []
            for h in range(i, j):
                y = x[0]
                for k, v in enumerate(x[1:], 1):
                    y = y + v if columns[k][h] > 0 else y - v
                out.append(y)
            p = exhibit(g, out)
            for k, v in enumerate(columns):
                assert apply(p, [int(k == h) for h in range(16)]) == list(v[i:j])
            m = metrics(p, 16)
            menus[i, j] = tuple(m[z]["gates"] for z in ("source", "eml")) + tuple(
                i + m[z]["batch"] for z in ("source", "eml")
            )
    return menus


def frontier(results, menu):
    from functools import cache

    sources = {name: results[name] for name in ("chain", "fork", "pair")}
    fresh = {
        name: tuple(t["fresh"][z]["gates"] for z in ("source", "eml"))
        + tuple(t["fresh"][z]["batch"] for z in ("source", "eml"))
        for name, t in sources.items()
    }
    lower = min(v[-1] for (i, j), v in menu.items() if j == 16)
    upper = max(v[-1] for v in [*menu.values(), *fresh.values()])
    assert upper >= 63

    @cache
    def best(i, cap, group):
        if i == 16:
            return (0, 0, "")
        choices = []
        for j in range(i + 1, 17):
            s, lowered, a, b = menu[i, j]
            if max(a, b) > cap:
                continue
            rest = best(j, cap, group)
            if rest is not None:
                x, y, label = rest
                choices.append((s + x, lowered + y, str(j) + " " + label))
        return min(choices, key=lambda w: (w[group], w[1 - group], w[2])) if choices else None

    profiles = []
    for group in range(2):
        for load in ("batch", "stream"):
            options = []
            for cap in range(lower - 1, upper + 1):
                candidates = [
                    (s, lowered, name)
                    for name, (s, lowered, a, b) in fresh.items()
                    if max(a, b) <= cap
                ]
                h = best(0, cap, group)
                if h:
                    candidates.append(h)
                if not candidates:
                    continue
                reset = min(candidates, key=lambda w: (w[group], w[1 - group], w[2]))
                # Every tested edit is a cyclic interval at the stated width.
                replay = {tuple(k): v for k, v in sources["chain"]["changes"]}
                restarts = [0]
                totals = list(reset[:2])
                phases = ("source", "eml")

                def fit(row):
                    return max(row[z][load] for z in phases) <= cap

                for i, key in enumerate(sources["chain"]["edits"], 1):
                    r = replay[tuple(key)]
                    if fit(r) and r[phases[group]]["gates"] < reset[group]:
                        gates = [r[z]["gates"] for z in phases]
                    else:
                        gates = reset
                        restarts.append(i)
                    for h in range(2):
                        totals[h] += gates[h]
                by_width = []
                for width, key, stats, starts in sources["chain"]["widths"]:
                    allowed = 0
                    use = 0
                    for a, b in starts:
                        crossed = (
                            max(a[1 if load == "stream" else 2], b[1 if load == "stream" else 2])
                            <= cap
                        )
                        allowed += crossed
                        use += crossed and (a, b)[group][0] < reset[group]
                    by_width.append([allowed, use])
                options.append([cap, reset, totals, restarts, by_width])
            profiles.append(dict(cost=phases[group], load=load, table=options))
    return dict(blocks=[[i, j, *v] for (i, j), v in menu.items()], policies=profiles)


def run(times, inputs):
    result = {}
    t = perf_counter()
    q, x = prior.planner.population(23023, 16)
    batch = prior.planner.batch(q + x)
    times["batch"] = perf_counter() - t
    for mode in (2, 3):
        t = perf_counter()
        columns, rows, expected, charges = prior.planner_data(batch, mode)
        name = "planner" + str(mode)
        result[name] = stream(columns, rows, expected, prior.dense(columns), False)
        result[name]["charges"] = charges
        times[name] = perf_counter() - t
    columns, rows, expected = prior.walsh_data()
    for name, data in prior.circuits().items():
        t = perf_counter()
        program = prior.walsh_program(data)
        z = stream(columns, rows, expected, program, True)
        z["depth_first"] = reorder(program)
        z["negative"] = sum(j < 0 for j in data["outputs"])
        z["scales"] = sorted(Counter(k for i, j, k in data["ops"] if k).items())
        result[name] = z
        times[name] = perf_counter() - t
    t = perf_counter()
    result["controls"] = [signed(b) for b in ((4, 3), (-2, -3))]
    times["controls"] = perf_counter() - t
    t = perf_counter()
    result["frontier"] = frontier(result, partition_menu())
    times["partition"] = perf_counter() - t
    return result

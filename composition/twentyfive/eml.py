"""Charge signed descriptors as live resources beside numeric EML state."""

import json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from math import lcm
from time import perf_counter

from ..campaign24 import ARCHIVE
from ..twentyfour import eml as old
from ..twentytwo.eml import apply, builder, exhibit

PHASES = ("source", "eml")
CAPS = (37, 38, 43)


def timeline(g, roots, width, m):
    support = 0
    for v in roots:
        support |= g.support[v]
    active = [j for j in range(len(g.nodes)) if support >> j & 1]
    where = {j: i + 1 for i, j in enumerate(active)}
    numeric = {
        int(args[0]): i
        for i, (op, *args) in enumerate(g.nodes)
        if op == "load" and isinstance(args[0], str)
    }
    assert len(numeric) == (len(roots) + 2 * m if m else width)
    fresh = [numeric[len(roots) + m + i] for i in range(m)]
    keep = set(roots) | set(fresh if m else numeric.values())
    start = {i: 0 for i in numeric.values()}
    end = {i: 0 for i in numeric.values()}
    first = {}
    for i in active:
        op, *args = g.nodes[i]
        start.setdefault(i, where[i])
        if op != "load":
            for j in args:
                assert j < i
                first.setdefault(j, where[i])
                end[j] = where[i]
    for i in keep:
        end[i] = len(active) + 1
    assert start.keys() == end.keys()
    for i in fresh:
        start[i] = first[i]
    # Inclusive intervals. Check every arithmetic step independently by live sets.
    plus = defaultdict(list)
    minus = defaultdict(list)
    for i, t in start.items():
        assert t <= end[i]
        plus[t].append(i)
        minus[end[i]].append(i)
    live = set()
    curve = []
    for t in range(len(active) + 2):
        live.update(plus[t])
        if 1 <= t <= len(active):
            i = active[t - 1]
            op, *args = g.nodes[i]
            if op != "load":
                assert i in live and all(j in live for j in args)
        if t == len(active) + 1:
            assert live == keep
        curve.append(len(live) + (width - m if m else 0))
        live.difference_update(minus[t])
    return where, curve, [first[i] for i in fresh]


def phases(program):
    g, r, z = program
    lower, lookup = g.lower()
    yield g, r, list(range(len(g.nodes)))
    yield lower, [lookup[v] for v in r], lookup


def billed(curve, spans):
    counts = [0] * (len(curve) + 1)
    for a, b in spans:
        assert 0 <= a <= b < len(curve)
        counts[a] += 1
        counts[b + 1] -= 1
    h = now = 0
    trace = []
    for t, x in enumerate(curve):
        now += counts[t]
        if x + now > h:
            h = x + now
            trace.append([t, h, x, now])
    return [h, trace]


def signed_program(terms, online=False):
    """Same arithmetic as XXIV. Associate every operand with its output accumulation."""
    g, x = builder(2)
    ys = [[] for _ in x]
    live = [set() for _ in terms]
    consumed = [set() for _ in terms]
    current = [None, None]
    pending = [None, None]

    def push(i, u, t):
        if current[i] is None:
            current[i] = u
            pending[i] = t
        else:
            current[i] = current[i] + u
            here = current[i].index
            consumed[t].add(here)
            if pending[i] is not None:
                consumed[pending[i]].add(here)
                pending[i] = None

    for t, (c, a, b) in enumerate(terms):
        s = old.prior.reduce_row(
            [v if w == 1 else 0 - v if w == -1 else w * v for v, w in zip(x, b) if w]
        )
        if c != 1:
            s = s * c
        for i, k in enumerate(a):
            if k:
                u = s if k == 1 else 0 - s if k == -1 else k * s
                live[t].add(u.index)
                if online:
                    push(i, u, t)
                else:
                    ys[i].append((u, t))
    if not online:
        for i, row in enumerate(ys):
            for u, t in row:
                push(i, u, t)
    p = exhibit(g, [u if u is not None else g.load(0) for u in current])
    return p, live, consumed


def signed_price(terms, ids, online):
    p, direct, consumed = signed_program(terms, online)
    matrix = old.dot(terms)
    assert all(
        apply(p, [int(i == j) for i in range(2)]) == matrix[j::2] for j in range(2)
    )
    result = []
    for name, (g, r, mapping) in zip(PHASES, phases(p)):
        where, curve, _ = timeline(g, r, 2, 0)
        # A seed is live from launch of its first arithmetic expression until
        # delivery of its last direct signed contribution to an output.
        source = p[0]
        launch = {}
        for i, (op, *args) in enumerate(source.nodes):
            v = mapping[i]
            if v not in where:
                continue
            if op == "load":
                launch[i] = where[v]
            else:
                branches = g.support[v]
                for a in args:
                    branches &= ~g.support[mapping[a]]
                first = min(
                    where[j]
                    for j in range(v + 1)
                    if branches >> j & 1 and g.nodes[j][0] != "load"
                )
                launch[i] = min(
                    [first] + [launch[a] for a in args if source.nodes[a][0] != "load"]
                )
        # Contributions have one occurrence each per term. Accumulations inherit
        # earlier partial sums as numeric inputs, never as new obligations.
        spans = []
        groups = []
        for t, functions in enumerate(direct):
            ev = functions | consumed[t]
            starts = []
            for i in ev:
                op, *args = source.nodes[i]
                if op == "load":
                    continue
                if i in consumed[t]:
                    v = mapping[i]
                    branches = g.support[v]
                    for a in args:
                        branches &= ~g.support[mapping[a]]
                    starts.append(
                        min(
                            where[j]
                            for j in range(v + 1)
                            if branches >> j & 1 and g.nodes[j][0] != "load"
                        )
                    )
                else:
                    starts.append(launch[i])
            a = min(starts or [0])
            b = max(where[mapping[i]] for i in ev)
            groups.append((a, b))
            spans.extend((a, b) for _ in ids[t])
        assert max(curve) == old.profile(g, r, 2, 0, False)["batch"][0]
        result.append(
            dict(
                gates=g.measure(r)["shared"],
                loads=g.measure(r)["loads"],
                base=max(curve),
                spans=groups,
                stream=billed(curve, spans),
                batch=billed(curve, [(0, b) for a, b in spans]),
                compressed=billed(curve, groups),
            )
        )
    return result


def witness(saved):
    assert json.loads(json.dumps(old.signed(tuple(saved["b"])))) == saved
    seeds = saved["seeds"]
    labels = []
    for i in range(saved["unit_labels"]):
        a, b = [
            tuple(
                sum(
                    Fraction(2) ** e * w[j]
                    for e, w in sorted(
                        {(s[t], tuple(s[t + 2])) for s in seeds if s[0] == i}
                    )
                )
                for j in range(2)
            )
            for t in (1, 2)
        ]
        labels.append((1, a, b))
    raw = []
    merged = Counter()
    groups = defaultdict(list)
    for n, (i, f, g, left_seed, r) in enumerate(seeds):
        c = Fraction(2) ** (f + g)
        raw.append((c, tuple(left_seed), tuple(r)))
        s, t = (next(x for x in v if x) for v in (left_seed, r))
        key = (tuple(s * x for x in left_seed), tuple(t * x for x in r))
        merged[key] += c * s * t
        groups[key].append(n)
    assert all(merged.values())
    compressed = [(merged[k], *k) for k in merged]
    assert old.dot(labels) == old.dot(raw) == old.dot(compressed)
    discounted = [
        (i, (c / 8, left_seed, r))
        for i, (c, left_seed, r) in enumerate(raw)
        if Fraction(1, 256) <= c / 8 < 1
    ]
    report = {}
    for key, terms, ids in (
        ("maps", labels, [[i] for i in range(len(labels))]),
        ("planes", raw, [[i] for i in range(len(raw))]),
        ("merged", compressed, [groups[k] for k in merged]),
        ("discounts", [t for i, t in discounted], [[i] for i, t in discounted]),
    ):
        ref = saved["programs"][key]
        assert list(map(str, old.dot(terms))) == ref["matrix"]
        offline = signed_price(terms, ids, False)
        for z, r in zip(PHASES, offline):
            assert [r["gates"], r["loads"], r["base"]] == [
                ref["stats"][z][k] for k in ("gates", "loads", "batch")
            ]
        online = signed_price(terms, ids, True)
        report[key] = dict(ids=ids, offline=offline, online=online)
    return dict(b=saved["b"], seeds=seeds, programs=report, rewrites=repriced(labels))


def min_batches(prices, cap):
    """Minimum block count then earliest cuts at a shared source and EML cap."""
    n = len(prices)
    states = [None] * n + [()]
    for a in range(n - 1, -1, -1):
        pool = [
            (b, *states[b])
            for b in range(a + 1, n + 1)
            if states[b] is not None and prices[a][b - 1] <= cap
        ]
        if pool:
            states[a] = min(pool, key=lambda t: (len(t), t))
    return states[0]


def menu(base, first, last):
    n = len(first)
    assert all(x < y for x, y in zip(first, first[1:]))
    assert all(x <= y for x, y in zip(first, last))
    curve = base.copy()
    for a, b in zip(first, last):
        for h in range(a, b + 1):
            curve[h] += 1
    sections = [max(curve[a:b]) for a, b in zip(first, [*first[1:], len(curve)])]
    start = max(curve[: first[0]])
    # The first block arrives at t=0. Other blocks arrive on first use.
    return [
        [
            max(
                [start + 2 * b if not a else 0]
                + [sections[z] + 2 * (b - z - 1) for z in range(a, b)]
            )
            for b in range(1, n + 1)
        ]
        for a in range(n)
    ]


def replay_blocks(curve, first, last, cuts):
    """Independent inclusive interval sweep of the winning block policies."""
    extras = []
    for a, b in zip((0, *cuts), cuts):
        t = first[a] if a else 0
        for j in range(a, b):
            extras.append((t, last[j]))
            if t < first[j]:
                extras.append((t, first[j] - 1))
    return billed(curve, extras)


def edit(e, columns, rows, expected, ref):
    m = len(e)
    p = old.prior.patch(columns, e)
    a = rows[0]
    b = a.copy()
    for j in e:
        b[j] += m * (-1) ** j
    values = expected[0] + [v[j] for v in (a, b) for j in e]
    target = [sum(x * w[i] for x, w in zip(b, columns)) for i in range(16)]
    assert apply(p, values) == target
    graph = p[0]
    owners = []
    for t, j in enumerate(e):
        diff = graph.ids[
            (
                "-",
                graph.ids[("load", str(16 + m + t))],
                graph.ids[("load", str(16 + t))],
            )
        ]
        uses = [
            i
            for i, (op, *args) in enumerate(graph.nodes)
            if op != "load" and diff in args
        ]
        assert len(uses) == 16 and [graph.nodes[i][0] for i in uses] == [
            "+" if x == 1 else "-" for x in columns[j]
        ]
        owners.append(max(uses))
    phases_report = []
    data = []
    prices = [[0] * m for i in range(m)]
    for name, (g, r, mapping), raw in zip(PHASES, phases(p), ref):
        where, curve, first = timeline(g, r, 16, m)
        last = [where[mapping[j]] for j in owners]
        stats = g.measure(r)
        gates = stats["shared"]
        assert [gates, max(curve), billed(curve, [(0, t - 1) for t in first])[0]] == raw
        charges = menu(curve, first, last)
        data.append((curve, first, last))
        for i in range(m):
            for j in range(i, m):
                prices[i][j] = max(prices[i][j], charges[i][j])
                assert charges[i][j] == (33 if name == "source" else 36) + 2 * (
                    j - i + 1
                )
        batch = replay_blocks(curve, first, last, (m,))[0]
        stream = replay_blocks(curve, first, last, tuple(range(1, m + 1)))[0]
        on_use = billed(curve, list(zip(first, last)))[0]
        assert batch == charges[0][-1] and stream == max(
            charges[i][i] for i in range(m)
        )
        assert on_use == stream
        phases_report.append(
            dict(
                gates=gates,
                loads=stats["loads"],
                ops=stats["ops"],
                numeric=raw[1:],
                batch=batch,
                stream=stream,
                spans=list(zip(first, last)),
            )
        )
    cuts = []
    for cap in CAPS:
        plan = min_batches(prices, cap)
        if plan:
            peak = [replay_blocks(*z, plan)[0] for z in data]
            assert max(peak) <= cap
            cuts.append([cap, plan, peak])
        else:
            cuts.append([cap, None, None])
    exhaustive = []
    if m == 8:
        lower = [None] * len(CAPS)
        for mask in range(1 << (m - 1)):
            path = tuple(i for i in range(1, m) if mask >> (i - 1) & 1) + (m,)
            high = max(prices[a][b - 1] for a, b in zip((0, *path), path))
            exhaustive.append(high)
            for i, cap in enumerate(CAPS):
                if high <= cap and (lower[i] is None or len(lower[i]) > len(path)):
                    lower[i] = path
        assert [len(x) if x else None for x in lower] == [
            len(x) if x else None for cap, x, y in cuts
        ]
    return dict(
        edit=e,
        target=target,
        phases=phases_report,
        cuts=cuts,
        peaks=sorted(Counter(exhaustive).items()),
    )


def policies(ref, variants):
    rows = []
    for cost in range(2):
        menu = next(
            p["table"]
            for p in ref["frontier"]["policies"]
            if p["cost"] == PHASES[cost] and p["load"] == "stream"
        )
        for cap in CAPS:
            _, reset, legacy, legacy_resets, widths = next(
                w for w in menu if w[0] == cap
            )
            for mode in ("batch", "blocked", "stream", "numeric"):

                def choose(x):
                    if x["phases"][cost]["gates"] >= reset[cost]:
                        return ()
                    m = len(x["edit"])
                    if mode == "numeric":
                        if max(v["numeric"][0] for v in x["phases"]) <= cap:
                            return tuple(range(1, m + 1))
                    elif mode == "blocked":
                        return next(w[1] for w in x["cuts"] if w[0] == cap)
                    elif max(v[mode] for v in x["phases"]) <= cap:
                        return (m,) if mode == "batch" else tuple(range(1, m + 1))
                    return ()

                starts = [0]
                gate = list(reset[:2])
                blocks = labels = loads = 0
                for i, e in enumerate(ref["chain"]["edits"], 1):
                    x = variants[tuple(e)]
                    plan = choose(x)
                    if plan:
                        blocks += len(plan)
                        loads += len(e)
                        labels += (mode != "numeric") * len(e)
                        curr = [t["gates"] for t in x["phases"]]
                    else:
                        starts.append(i)
                        curr = reset[:2]
                    gate = [u + v for u, v in zip(gate, curr)]
                if mode == "numeric":
                    assert gate == legacy and starts == legacy_resets
                runs = []
                for width in range(1, 17):
                    q = [
                        choose(variants[tuple((start + j) % 16 for j in range(width))])
                        for start in range(16)
                    ]
                    runs.append([sum(bool(x) for x in q), sum(len(x) for x in q if x)])
                rows.append(
                    dict(
                        mode=mode,
                        cap=cap,
                        cost=PHASES[cost],
                        restart=reset,
                        reset_steps=starts,
                        gates=gate,
                        batches=blocks,
                        patch_numeric=loads,
                        patch_labels=labels,
                        widths=runs,
                    )
                )
    return rows


def run(times, inputs):
    begin = perf_counter()
    prev = json.loads((ARCHIVE / "eml.json").read_text())
    controls = [witness(s) for s in prev["controls"]]
    times["planes"] = perf_counter() - begin
    begin = perf_counter()
    columns, rows, expected = old.prior.walsh_data()
    variants = {}
    for m, e, stats, trials in prev["chain"]["widths"]:
        for i, z in enumerate(trials):
            q = tuple((i + j) % 16 for j in range(m))
            variants[q] = edit(q, columns, rows, expected, z)
    times["cyclic"] = perf_counter() - begin
    begin = perf_counter()
    for key, stats in prev["chain"]["changes"]:
        q = tuple(key)
        ref = [[stats[z][t] for t in ("gates", "stream", "batch")] for z in PHASES]
        if q not in variants:
            variants[q] = edit(q, columns, rows, expected, ref)
    for i, e in enumerate(prev["chain"]["edits"]):
        p = old.prior.patch(columns, e)
        values = expected[i] + [rows[t][j] for t in (i, i + 1) for j in e]
        assert apply(p, values) == expected[i + 1]
    result = policies(prev, variants)
    times["schedules"] = perf_counter() - begin
    return dict(controls=controls, policies=result, edits=list(variants.values()))


def repriced(terms):
    """Finite control. Keep both signed maps resident throughout the computation."""
    out = []
    for reverse, swap, integer, binary, at_sum, scale_last in product(
        (False, True), repeat=6
    ):
        if scale_last and not at_sum:
            continue
        order = terms[::-1] if reverse else terms
        g, x = builder(2)

        def mul(x, v):
            if binary and Fraction(v).denominator == 1:
                k = abs(int(v))
                assert k
                y = x
                for c in bin(k)[3:]:
                    y = y + y
                    if c == "1":
                        y = y + x
                return y if v > 0 else 0 - y
            return v * x if swap else x * v

        outer = order[0][1]
        assert all(c == 1 and u == outer for c, u, v in order)
        den = lcm(*(c.denominator for _, u, v in order for c in v)) if integer else 1
        z = []
        for c, u, b in order:
            t = old.prior.reduce_row([mul(v, w * den) for v, w in zip(x, b)])
            if den != 1 and not scale_last:
                t = mul(t, Fraction(1, den))
            z.append(t)
        if at_sum:
            total = old.prior.reduce_row(z)
            if den != 1 and scale_last:
                total = mul(total, Fraction(1, den))
            r = [mul(total, v) for v in outer]
        else:
            r = [old.prior.reduce_row([mul(t, v) for t in z]) for v in outer]
        p = exhibit(g, r)
        expected = old.dot(terms)
        assert all(
            apply(p, [int(i == j) for i in range(2)]) == expected[j::2]
            for j in range(2)
        )
        costs = []
        for h, roots, lookup in phases(p):
            where, curve, first = timeline(h, roots, 2, 0)
            costs.append([h.measure(roots)["shared"], max(curve) + 2])
        out.append([[reverse, swap, integer, binary, at_sum, scale_last], costs])
    return out

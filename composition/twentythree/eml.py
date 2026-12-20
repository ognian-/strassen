"""Reprice signed updates to the planner and the XXIII two-update Walsh circuits."""

from collections import Counter
from fractions import Fraction
from time import perf_counter

from ..eml import bits
from ..twentytwo import comparisons as planner
from ..twentytwo.eml import apply, builder, exhibit
from .pascal import rows_for
from .walsh import circuits


def reduce_row(values):
    z = values[0]
    for v in values[1:]:
        z = z + v
    return z


def dense(columns):
    g, x = builder(len(columns))
    outputs = []
    for i in range(len(columns[0])):
        values = [a if c[i] > 0 else 0 - a for a, c in zip(x, columns) if c[i]]
        outputs.append(reduce_row(values))
    return exhibit(g, outputs)


def walsh_program(data):
    g, x = builder(16)
    wires = [None] + [(v, 1) for v in x]

    def get(i):
        z, s = wires[abs(i)]
        return z, s if i > 0 else -s

    for i, j, k in data["ops"]:
        u, a = get(i)
        if k:
            wires.append((u * Fraction(2) ** k, a))
        else:
            v, b = get(j)
            wires.append((u + v if a == b else u - v, a))
    return exhibit(g, [u if a == 1 else 0 - u for u, a in map(get, data["outputs"])])


def patch(columns, changed):
    m = len(columns[0])
    g, x = builder(m + 2 * len(changed))
    out = x[:m]
    for h, j in enumerate(changed):
        diff = x[m + len(changed) + h] - x[m + h]
        for i, k in enumerate(columns[j]):
            if k:
                out[i] = out[i] + diff if k > 0 else out[i] - diff
    return exhibit(g, out)


def schedule(columns, rows, expected, fresh, times, name):
    start = perf_counter()
    width = len(columns)
    height = len(columns[0])
    for j in range(width):
        unit = [int(i == j) for i in range(width)]
        assert apply(fresh, unit) == list(columns[j])
    edits = [tuple(j for j in range(width) if x[j] != y[j]) for x, y in zip(rows, rows[1:])]
    updates = {e: patch(columns, e) for e in set(edits)}
    modes = []
    for policy in ("fresh", "carry", "period2", "best_source", "best_eml"):
        plans = []
        reset = []
        work = []
        for i, x in enumerate(rows):
            use = i == 0 or policy == "fresh" or (policy == "period2" and not i % 2)
            if i:
                edit = edits[i - 1]
                repl = updates[edit]
                if policy.startswith("best"):
                    group = policy.split("_")[1]
                    use = fresh[2][group]["shared"] <= repl[2][group]["shared"]
            if use:
                p = fresh
                reset.append(i)
                values = x
            else:
                p = repl
                values = work[-1] + [rows[t][j] for t in (i - 1, i) for j in edit]
            plans.append(p)
            work.append(apply(p, values))
        assert work == expected
        row = dict(
            policy=policy, restarts=reset, kept=width + height if len(reset) < len(rows) else 0
        )
        for group in ("source", "eml"):
            stats = [p[2][group] for p in plans]
            row[group] = dict(
                ops=sum(s["shared"] for s in stats),
                loads=sum(s["loads"] for s in stats),
                depth=max(s["depth"] for s in stats),
                live=max(s["live"] for s in stats),
                counts=sum((s["ops"] for s in stats), Counter()),
            )
        modes.append(row)
    times[name] = perf_counter() - start
    return dict(
        name=name,
        width=width,
        height=height,
        edits=edits,
        outputs=expected,
        heights=[max(bits(y) for y in row) for row in expected],
        policies=modes,
    )


def planner_data(batch, mode):
    orders = [tuple((j + k) % 14 for j in range(14)) for k in range(14)]
    groups = []
    expected = []
    charges = []
    for i in range(3):
        data = planner.intervene(batch, mode, i)
        records = rows_for(data)
        merged = Counter()
        for (f, c), v in records.items():
            support = 0
            for k, order in enumerate(orders):
                label = next(j for j in order if (f | c) >> j & 1)
                if c >> label & 1:
                    support |= 1 << k
            if support:
                merged[support] += v
        gs, rs = planner.rows(data)
        charges.append(
            dict(
                terms=len(records),
                groups=len(merged),
                raw=len(rs) * sum(len(ids) for c, ids in gs),
                masks=[s for s in sorted(merged)],
            )
        )
        groups.append(merged)
        expected.append([planner.direct(data, order) for order in orders])
    masks = sorted(set.union(*(set(g) for g in groups)))
    columns = [tuple(m >> i & 1 for i in range(14)) for m in masks]
    rows = [[g[m] for m in masks] for g in groups]
    return columns, rows, expected, charges


def walsh_data():
    columns = [tuple((-1) ** ((i & j).bit_count() % 2) for i in range(16)) for j in range(16)]
    rows = [[(-1) ** j for j in range(16)]]
    for i, w in enumerate([1, 2, 4, 8, 8, 4, 2, 1] * 2):
        r = rows[-1].copy()
        for h in range(w):
            j = (3 * i + h) % 16
            r[j] += (i + 1) * (-1) ** j
        rows.append(r)
    outputs = [[sum(row[j] * columns[j][i] for j in range(16)) for i in range(16)] for row in rows]
    return columns, rows, outputs


def run(times, inputs):
    begin = perf_counter()
    q, x = planner.population(23023, 16)
    batch = planner.batch(q + x)
    times["batch"] = perf_counter() - begin
    out = []
    for mode in (2, 3):
        start = perf_counter()
        columns, rows, expected, charges = planner_data(batch, mode)
        p = dense(columns)
        times["planner_compile_" + str(mode)] = perf_counter() - start
        result = schedule(columns, rows, expected, p, times, "planner" + str(mode))
        result["charges"] = charges
        out.append(result)
    columns, rows, expected = walsh_data()
    for name, data in circuits().items():
        p = walsh_program(data)
        r = schedule(columns, rows, expected, p, times, name)
        r["ops"] = len(data["ops"])
        r["scales"] = sorted(Counter(k for i, j, k in data["ops"] if k).items())
        r["negative"] = sum(j < 0 for j in data["outputs"])
        out.append(r)
    return out

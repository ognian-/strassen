"""Paired axis changes, exact labelled union errors and controlled edit prices."""

import json
from collections import Counter, defaultdict
from functools import cache
from itertools import product
from random import Random
from time import perf_counter

from ..fold_pilot import profile
from ..twentyone.union import ARCHIVE, basis, indices, u


def intersections(width, rows, axes, shared):
    """Acquire one decoder per physical set. Slots stay separate on output."""

    def state(labels):
        if not labels:
            return u.reduce_flags([]), [[], [], []], (0, 0, 0, 0, 0, 0)
        prev, s, _ = solve(labels[:-1])
        x = labels[-1]
        joint = u.reduce_flags(rows[x], prev)
        f = u.flags(joint)
        separate = (
            f
            if len(labels) == 1
            else [basis(a + b) for a, b in zip(s, solve((x,))[1], strict=True)]
        )
        dims = tuple(map(len, separate + f))
        return joint, separate, dims

    solve = shared or cache(state)
    values = [solve(tuple(sorted({axes[i] for i in indices(m)})))[2] for m in range(256)]
    return values, solve


def union_table(width, dims, d):
    a = [1 << (width - t[d]) for t in dims]
    b = [1 << (width - t[d + 3]) for t in dims]
    terms = u.coefficients([x - y for x, y in zip(a, b, strict=True)])
    delta = u.zeta(terms)
    actual = [(1 << width) - x for x in u.zeta(u.coefficients(a))]
    other = [(1 << width) - x for x in u.zeta(u.coefficients(b))]
    if delta != [z - x for x, z in zip(actual, other)]:
        raise ArithmeticError("error sign")
    # Recover exact parity membership masks from upper intersections.
    patterns = a.copy()
    for i in range(8):
        for m in range(256):
            if not m >> i & 1:
                patterns[m] -= patterns[m | (1 << i)]
    if min(patterns) < 0 or sum(patterns) != 1 << width:
        raise ArithmeticError("membership patterns")
    if actual != [(1 << width) - x for x in reversed(u.zeta(patterns))]:
        raise ArithmeticError("exact union")
    return terms, delta, actual


def details(terms, delta, actual):
    diagonal = [0] * 9
    for m, x in enumerate(terms):
        diagonal[m.bit_count()] += x
    # A first failure at minimum support has no earlier nonzero subterms.
    size = min((m.bit_count() for m, x in enumerate(terms) if x), default=None)
    first = [[m, x, actual[m]] for m, x in enumerate(delta) if x and m.bit_count() == size]
    nonmono = sum(
        1
        for m in range(256)
        for i in range(8)
        if not m >> i & 1 and actual[m] + delta[m] > actual[m | 1 << i] + delta[m | 1 << i]
    )
    if any(actual[m] > actual[m | 1 << i] for m in range(256) for i in range(8)):
        raise ArithmeticError("monotonicity")
    return [
        diagonal,
        first,
        actual[-1],
        delta[-1],
        sum(x < 0 for x in delta),
        sum(x > 0 for x in delta),
        nonmono,
    ]


def engine(tables, costs):
    t = perf_counter()
    keys = [0] * 256
    for table in tables:
        for i, k in enumerate(profile(table)):
            keys[i] |= k
    vals = list(zip(*tables))
    costs["invert"] += perf_counter() - t

    def machine(clear):
        t = perf_counter()
        states = [m & keys[0] for m in range(256)] if clear else keys
        rep = {s: m for m, s in enumerate(states)}
        actions = [lambda m, i=i: m | 1 << i for i in range(8)]
        if clear:
            actions += [lambda m, i=i: m & ~(1 << i) for i in range(8)]
        edge = {s: [states[f(m)] for f in actions] for s, m in rep.items()}
        out = {s: vals[m] for s, m in rep.items()}
        costs["transitions" if clear else "insert_transitions"] += perf_counter() - t
        for m, k in enumerate(states):
            if vals[m] != out[k] or edge[k] != [states[f(m)] for f in actions]:
                raise ArithmeticError("decoder replay")
        return states[0], edge, out

    return machine(False), machine(True)


def replay(control, requests, reset):
    root, edges, out = control
    state = root
    current = 0
    steps = resets = 0
    answer = []
    for m, t in requests:
        if reset and current & ~m:
            state = root
            current = 0
            resets += 1
        for i in indices(current & ~m):
            state = edges[state][8 + i]
            steps += 1
        for i in indices(m & ~current):
            state = edges[state][i]
            steps += 1
        current = m
        answer.append(out[state][t])
    return answer, steps, resets


def cold(width, rows, axes, m, d):
    # Fresh traversal of the requested downset. No computed ranks survive a query.
    states = {0: (u.reduce_flags([]), [[], [], []])}
    singles = {i: u.flags(u.reduce_flags(rows[axes[i]])) for i in indices(m)}
    count = 0
    total = 0
    sub = 0
    while sub != m:
        sub = (sub - m) & m
        bit = sub.bit_length() - 1
        prev, separate = states[sub ^ (1 << bit)]
        lift = u.reduce_flags(rows[axes[bit]], prev)
        sep = [basis(a + b) for a, b in zip(separate, singles[bit])]
        difference = (1 << (width - len(sep[d]))) - (1 << (width - len(u.flags(lift)[d])))
        total += (-1) ** sub.bit_count() * difference
        states[sub] = lift, sep
        count += 1
    return total, count


def tiny(rows, axes):
    # Retain exactly three loop coordinates, without using elimination for the count.
    mini = {k: [v[:3] for v in rows[k]] for k in axes}
    dims, _ = intersections(3, mini, axes, None)
    records = []
    for d in range(3):
        q = 2 << d
        available = [set() for _ in range(256)]
        for x in product(range(q), repeat=3):
            m = sum(
                1 << i
                for i, b in enumerate(axes)
                if all(sum(a * c for a, c in zip(x, v)) % q == 0 for v in mini[b])
            )
            t = m
            while True:
                available[t].add(tuple(j % 2 for j in x))
                if not t:
                    break
                t = (t - 1) & m
        _, delta, actual = union_table(3, dims, d)
        for m in range(256):
            one = [available[1 << i] for i in indices(m)]
            if (
                len(available[m]) != 1 << (3 - dims[m][d + 3])
                or len(available[0].intersection(*one)) != 1 << (3 - dims[m][d])
                or len(set().union(*one)) != actual[m]
            ):
                raise ArithmeticError("direct projection")
        records.append([q, sum(bool(x) for x in delta), actual[-1]])
    return records


def run(times, inputs):
    panel = json.loads((ARCHIVE / "union.json").read_text())["panels"]
    loops = {c["centre"]: c["loops"] for c in u.charts()}
    jobs = defaultdict(list)
    for i, r in enumerate(panel):
        jobs[r["centre"], tuple(r["extra"])].append(i)
    stored = {}
    report = []
    cases = []
    ledger = Counter()
    clocks = Counter()
    controls = []
    examples = {}
    for c, paths in loops.items():
        w = len(paths)
        current = [(extra, ids) for (n, extra), ids in jobs.items() if n == c]
        if not current:
            continue
        f = max(max(extra) for extra, _ in current) + 1
        bases = sorted({*u.BASES, *(x for extra, _ in current for x in extra), f, f + 1})
        t = perf_counter()
        rows = {b: u.observe(paths, b) for b in bases}
        clocks["rows"] += perf_counter() - t
        ledger["physical_bases"] += len(rows)
        cache_state = None
        for (a, b), ids in current:
            axes = [(*u.BASES, x, y) for x in (a, f, f + 1) for y in (b, f, f + 1)]
            if (a, b) == current[0][0]:
                controls.append([c, tiny(rows, axes[0]), tiny(rows, axes[4])])
            errors, exact, ref = [], [], []
            for ax in axes:
                key = (c, ax)
                if key not in stored:
                    t = perf_counter()
                    dims, cache_state = intersections(w, rows, ax, cache_state)
                    clocks["acquire"] += perf_counter() - t
                    t = perf_counter()
                    rr = [union_table(w, dims, d) for d in range(3)]
                    clocks["table"] += perf_counter() - t
                    idx = len(cases)
                    # Each byte is one rank. Order A1,A2,A3,B1,B2,B3 per slot subset.
                    cases.append(
                        [
                            c,
                            w,
                            list(ax[-2:]),
                            bytes(x for t0 in dims for x in t0).hex(),
                            [details(*v) for v in rr],
                        ]
                    )
                    stored[key] = idx, rr
                idx, rr = stored[key]
                ref.append(idx)
                for d, (h, delta, actual) in enumerate(rr):
                    errors.append(delta)
                    exact.append(actual)
                    k = f"depth_{d + 1}_"
                    ledger[k + "slots"] += 1
                    ledger[k + "nonzero"] += int(any(delta))
                    ledger[k + "hidden"] += int(any(delta) and not delta[-1])
                    ledger[k + "vanishing_diagonal"] += int(
                        any(h) and not any(cases[idx][-1][d][0])
                    )
                    ledger[k + "negative"] += sum(x < 0 for x in delta)
                    ledger[k + "positive"] += sum(x > 0 for x in delta)
                    ledger[k + "wrong_monotone"] += cases[idx][-1][d][-1]
                    if any(delta) and not delta[-1]:
                        examples.setdefault("hidden", [idx, d + 1, cases[idx][-1][d][1]])
                if ax[6] == ax[7]:
                    for _, v, y in rr:
                        for m in range(64):
                            if len({(v[m | h], y[m | h]) for h in (64, 128, 192)}) != 1:
                                raise ArithmeticError("duplicated observations")
            ins, edit = engine(errors, clocks)
            # The stronger decoder also reports true cardinalities.
            paired = engine(errors + exact, Counter())
            size = [len(t0[1]) for t0 in (ins, edit, *paired)]
            for i in ids:
                req = [(m, j % 27) for j, m in enumerate(Random(22080 + i).sample(range(256), 256))]
                t = perf_counter()
                fast, moves, _ = replay(edit, req, False)
                clocks["decode"] += perf_counter() - t
                t = perf_counter()
                alt, inserts, resets = replay(ins, req, True)
                clocks["insert_decode"] += perf_counter() - t
                t = perf_counter()
                fresh = [cold(w, rows, axes[j // 3], m, j % 3) for m, j in req]
                clocks["cold"] += perf_counter() - t
                if (
                    fast != alt
                    or fast != [x for x, _ in fresh]
                    or fast != [errors[j][m] for m, j in req]
                ):
                    raise ArithmeticError("same stream")
                work = sum(n for _, n in fresh)
                report.append(
                    [i, ref, size, moves, inserts, resets, work, sum(bool(x) for x in fast)]
                )
                ledger.update(
                    queries=len(req), edits=moves, inserts=inserts, resets=resets, cold=work
                )
        ledger["shared_intersections"] += cache_state.cache_info().currsize - 1
        cache_state.cache_clear()
    times.update(clocks)
    return {
        "counts": ledger,
        "records": sorted(report),
        "cases": cases,
        "direct": controls,
        "examples": examples,
    }

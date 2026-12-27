"""Held-out M6–M8 files, including paid access and the matched controls."""

import itertools
from collections import Counter
from math import fsum, log2
from time import perf_counter

from ._files import cohort, offsets
from ._motion import (
    ACCESS,
    MODELS,
    VALUES,
    WIDTHS,
    fixed_choices,
    forced_start,
    group,
    table,
)
from ._motioncodec import library, optimize, read, trial_access, write
from ._prioritysets import build


def conditional(data):
    """Empirical next label given the last two and the prediction on that history."""
    names = [VALUES.index(x) + 1 for x in data if x in VALUES]

    def norm(rows):
        return fsum(k * log2(k) for k in Counter(rows).values())

    answer = {}
    for m in ("square", "line", "delta"):
        t = table(m)
        s = 0
        frame = []
        for j in names:
            frame.append(t.pred[s])
            s = t.advance(s, j)
        pair = list(itertools.pairwise(names))
        plain = norm(pair[:-1]) - norm(zip(pair, names[2:]))
        more = norm(zip(pair, frame[2:])) - norm(zip(pair, frame[2:], names[2:]))
        repeats = sum(a == b for a, b in pair[:-1])
        answer[m] = [
            len(names) - 2,
            repeats,
            round(plain * 1e6),
            round((plain - more) * 1e6),
        ]
    return answer


def choose(lib, data, t, access):
    """All whole-file costs and the first optimum in the registered order."""
    matrix = []
    policies = (0, 1, 2) if access else (0, 2)
    n = len(data)
    scores = {}
    for w in WIDTHS:
        for policy in policies:
            if access and not policy:
                first = lib.price(
                    data,
                    n,
                    w,
                    access,
                    policy,
                    t.pred,
                    t.step,
                    t.size,
                    t.orientations,
                    None,
                )
                cost = group(n, access, policy) + first // 2**35
            else:
                cost, bits, path = optimize(lib, data, t, w, access, policy)
                scores[w, policy] = bits, path
            matrix.append(cost)
    minimum = min(matrix)
    ties = []
    for i, cost in enumerate(matrix):
        if cost != minimum:
            continue
        j, k = divmod(i, len(policies))
        w, policy = WIDTHS[j], policies[k]
        if (w, policy) not in scores:
            actual, bits, path = optimize(lib, data, t, w, access, policy)
            assert cost == actual
        else:
            bits, path = scores[w, policy]
        ties.append((bits, j, policy, path))
    bits, j, policy, path = min(ties)
    return matrix, (minimum, bits, j, policy, path)


def checked(data, t, w, d, p, path, goal=None):
    msg, bill, updates = write(data, t, w, d, p, path)
    bits = sum(bill[3:-1])
    if goal is not None and (len(msg), bits) != goal:
        raise AssertionError((goal, len(msg), bits))
    assert read(msg) == data
    return msg, bill, updates


def elapsed(times, key, start):
    times[key] = times.get(key, 0.0) + perf_counter() - start


def benchmark(lib, data, t, d, queries, times):
    tick = perf_counter()
    matrix, winner = choose(lib, data, t, d)
    n, bits, j, policy, path = winner
    elapsed(times, "search", tick)
    tick = perf_counter()
    msg, bill, updates = write(data, t, WIDTHS[j], d, policy, path)
    assert (len(msg), sum(bill[3:-1])) == (n, bits)
    elapsed(times, "write", tick)
    tick = perf_counter()
    assert read(msg) == data
    elapsed(times, "sweep", tick)
    tick = perf_counter()
    replay = trial_access(lib, t, msg, data, queries)
    elapsed(times, "random", tick)
    if t.model == "square":
        carry = t.transport()
        matrix2, winner2 = choose(lib, data, carry, d)
        assert matrix2 == matrix and winner2 == winner
        assert write(data, carry, WIDTHS[j], d, policy, path)[0] == msg
    return [*matrix, j, policy, *bill, *updates, *replay]


def diagnostics(lib, data, t, path):
    msg, bill, _ = checked(data, t, 1, 0, 0, path)
    if t.model == "square":
        assert msg == write(data, t.transport(), 1, 0, 0, path)[0]
    n, bits, forced = optimize(lib, data, t, 1, 0, 3)
    checked(data, t, 1, 0, 3, forced, (n, bits))
    return [len(msg), sum(bill[3:-1]), n, bits]


def winners(details, access):
    return [
        m
        for m in MODELS
        if min(details[m][str(access)][:-17])
        == min(min(details[q][str(access)][:-17]) for q in MODELS)
    ]


def run(times, inputs):
    begin = perf_counter()
    tables = {m: table(m) for m in MODELS}
    elapsed(times, "tables", begin)
    begin = perf_counter()
    files = {}
    detail = {}
    strict = {}
    memory = Counter()
    entropy = {}
    with build("motion", ("-fPIC", "-shared")) as path:
        lib = library(path)
        elapsed(times, "compile_load", begin)
        for t in (2, 3):
            for key, data in cohort(t).items():
                name = f"{t}.{key}"
                g = int(key.split(".")[0])
                queries = offsets(t, g)
                fees = files[name] = {}
                trace = detail[name] = {
                    "length": len(data),
                    "restart": forced_start(data),
                }
                common = fixed_choices(data)
                if g in (10, 11, 12):
                    entropy[name] = conditional(data)
                for m, tab in tables.items():
                    trace[m] = {"fixed_forced": diagnostics(lib, data, tab, common)}
                    for d in ACCESS:
                        row = benchmark(
                            lib, data, tab, d, queries, times.setdefault(f"{m}/{d}", {})
                        )
                        trace[m][str(d)] = row
                        costs = row[:-17]
                        n = min(costs)
                        fees[f"motion_{m}/{d}"] = [n, n]
                        # DP bytes in the largest invocation. Additional returned
                        # witness and Python memory are accounted separately.
                        cells = 8 if d and n in costs[::3] else 1
                        peak = 8 * (len(data) + 1) * tab.size * cells
                        memory[m] = max(memory[m], peak)
                sets = {d: winners(trace, d) for d in ACCESS}
                trace["selected"] = []
                for d in ACCESS:

                    def order(m, trace=trace, d=d):
                        row = trace[m][str(d)]
                        return sum(row[-12:-5]), MODELS.index(m)

                    chosen = min(sets[d], key=order)
                    trace["selected"].append(chosen)
                    fees[f"motion_selector/{d}"] = fees[f"motion_{chosen}/{d}"]
                for a, b in ((0, 64), (0, 256), (256, 64)):
                    if set(sets[a]).isdisjoint(sets[b]):
                        strict.setdefault(f"{a}/{b}", {})[name] = [sets[a], sets[b]]
    return {
        "files": files,
        "detail": detail,
        "strict": strict,
        "condition": entropy,
        "native_dp_bytes": dict(memory),
        "largest_input": max(row["length"] for row in detail.values()),
        "states_table_bytes": {
            m: [tab.size, tab.footprint()] for m, tab in tables.items()
        },
        "legend": {
            "fees": "Cold and amortized file bytes coincide. No private parameters.",
            "costs": "Width 1,2,4,mixed crossed with carry, restart at chunk (bounded only), reset per record",
            "following": "Width ID, policy, eleven bit charges, updates, last unused updates before reset/end, 128-query decoded bytes and body bytes read",
            "charges": "Header, offset fields, carried state, width, record tag, rank, literals, gamma, paid orientation, tail, padding",
            "fixed_forced": "Bytes and unpadded body bits for common records, then for optimized width one with forced restart",
            "condition": "Predictions, after repeats, empirical next label conditional cost given pair and decrease with retained prediction, both in microbits for whole trace",
            "selected": "Models selected sequentially and at 64 and 256",
        },
    }

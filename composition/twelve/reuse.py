"""Price distinct arithmetic nodes by the union of output dependency cones."""

import json
from collections import Counter
from math import comb
from random import Random
from statistics import median
from string import ascii_lowercase
from time import perf_counter

from ..geometry import indices
from ..shared import Circuit
from .execution import split, x


def gates(wires, ops, outputs, offset=0):
    v = list(wires)
    for i, op in enumerate(ops, offset):
        a, b = op[:2]
        v.append((1 << i) | v[abs(a) - 1] | (v[abs(b) - 1] if b else 0))
    return [v[abs(j) - 1] for j in outputs], offset + len(ops)


def matrix(report, r):
    left, right, back = [report["stages"][j]["program"] for j in r["stages"]]
    a, k = gates([0] * 9, left["gates"], left["outputs"])
    b, k = gates([0] * 9, right["gates"], right["outputs"], k)
    prod = [u | v | (1 << (k + i)) for i, (u, v) in enumerate(zip(a, b, strict=True))]
    out = Circuit(0, back["gates"], back["outputs"]).transpose(9)
    w, k = gates(prod, out.gates, out.outputs, k + len(prod))
    if k != 23 + r["price"] or direct(w, (1 << 9) - 1) != k:
        raise ArithmeticError("matrix ledger")
    return w


def direct(w, mask):
    v = 0
    for i in indices(mask):
        v |= w[i]
    return v.bit_count()


def incidence(w):
    rows = Counter()
    for i, m in enumerate(w):
        for j in indices(m):
            rows[j] |= 1 << i
    return Counter(rows.values())


def totals(patterns, mask, order):
    """Compress intersections by multiplicity, then apply inclusion-exclusion."""
    h = Counter()
    for u, n in patterns.items():
        h[(mask & u).bit_count()] += n
    s = 0
    out = []
    for j in range(1, order + 1):
        s += (-1) ** (j + 1) * sum(v * comb(k, j) for k, v in h.items() if k >= j)
        out.append(s)
    return out


def incremental(w, masks):
    count = Counter()
    value = prev = 0
    for m in masks:
        for i in indices(m ^ prev):
            sign = 1 if (m >> i) & 1 else -1
            for j in indices(w[i]):
                count[j] += sign
                if count[j] == 0:
                    value -= 1
                elif count[j] == 1 and sign == 1:
                    value += 1
        yield value
        prev = m


def survey(w, times):
    n = len(w)
    patterns = incidence(w)
    # Gray order for the 9-output case. Longer queries walk each bit in
    # both directions, including densely occupied and empty requests.
    masks = [i ^ (i >> 1) for i in range(512)]
    if n > 9:
        masks = [0]
        rng = Random(1200 + n)
        while len(masks) < 512:
            order = list(range(n))
            rng.shuffle(order)
            for i in order:
                masks.append(masks[-1] ^ (1 << i))
        masks = masks[:512]

    def compressed():
        p = incidence(w)
        return [sum(v for u, v in p.items() if u & m) for m in masks]

    def series():
        p = incidence(w)
        return [totals(p, m, n)[-1] for m in masks]

    methods = dict(
        bitset=lambda: [direct(w, m) for m in masks],
        incremental=lambda: list(incremental(w, masks)),
        patterns=compressed,
        ie=series,
    )
    elapsed = {k: [] for k in methods}
    expected = methods["bitset"]()
    for i in range(8):
        for k in list(methods) if i % 2 else reversed(methods):
            start = perf_counter()
            values = methods[k]()
            dt = perf_counter() - start
            if values != expected:
                raise ArithmeticError(k)
            if i:
                elapsed[k].append(dt)
    times.update({k: median(v) for k, v in elapsed.items()})
    approx = [totals(patterns, m, 3) for m in masks]
    errors = []
    for j, series_j in enumerate(zip(*approx)):
        d = [(-1) ** j * (b - a) for a, b in zip(expected, series_j)]
        if min(d) < 0:
            raise ArithmeticError("Bonferroni")
        errors.append([sum(v > 0 for v in d), max(d)])
    return dict(
        cones=w,
        queries=len(masks),
        patterns=len(patterns),
        errors=errors,
        full=totals(patterns, (1 << n) - 1, n),
    )


def select(cones):
    """Compare actual costs after the compiler choice, breaking ties by host ID."""
    patterns = list(map(incidence, cones))
    out = []
    for m in range(1, 512):
        true = [direct(w, m) for w in cones]
        choices = []
        for column in zip(*(totals(p, m, 3) for p in patterns)):
            i = column.index(min(column))
            choices.append([i, column[i], true[i]])
        out.append([true.index(min(true)), min(true), choices])
    return out


def transfer(w, rows):
    g, roots, _ = x.graph()
    out = []
    for r in rows:
        t = split(r["seed"], r["group"], r["width"])[2]
        failures = [x.constraints(row) for row in t]
        trial = []
        for order in (x.FROZEN, r["order"]):
            masks = []
            for row, values in zip(t, failures):
                m = 0
                for j in order:
                    m |= 1 << j
                    if values[j]:
                        break
                masks.append(m)
                truth, n = x.replay(g, roots, dict(zip(ascii_lowercase, row)), order)
                if truth != (not any(values)) or n != direct(w, m):
                    raise ArithmeticError("lazy cost")
            trial.append(sum(incremental(w, masks)))
        if trial != r["nodes"][:2]:
            raise ArithmeticError("replay")
        out.append(trial)
    return out


def run(times, inputs):
    def read(k):
        return json.loads((inputs / (k + ".json")).read_text())

    c = read("compiler")
    wires = [matrix(c, r) for r in c["results"]]
    winner = c["winners"][1]["index"]
    tasks = {"matrix": wires[winner]}
    for k in ("all", "different_raw", "different_boundary", "distinct_live_suffix"):
        q = read("walsh")["circuits"][k]
        w, n = gates([0] * 16, q["ops"], q["outputs"])
        if direct(w, 65535) != n or n != q["price"] + 16:
            raise ArithmeticError("Walsh ledger")
        tasks["walsh_" + k] = w
    g, roots, _ = x.graph()
    checks = [g.support[r] | (1 << (len(g.nodes) + i)) for i, r in enumerate(roots)]
    tasks["execution"] = checks
    results = {k: survey(w, times.setdefault(k, {})) for k, w in tasks.items()}
    return dict(tasks=results, choices=select(wires), execution=transfer(checks, read("execution")))

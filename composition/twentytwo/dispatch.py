"""Edited requests on all 149 signed XIII hosts with independently replayed cones."""

import json
from collections import defaultdict
from statistics import median
from time import perf_counter

from ..campaign13 import ARCHIVE
from ..shared import Circuit
from ..thirteen.labels import direct, fixed, hit, indices, matrix, profile
from .compiler import p


def signed(panel, row):
    left, right, back = [panel["stages"][j]["program"] for j in row["stages"]]
    out = Circuit(0, back["gates"], back["outputs"]).transpose(9)
    ops = []

    def emit(op, u, v):
        ops.append([op, u, v])
        return 18 + len(ops)

    def layer(gates, outputs, src):
        v = [0, *src]

        def get(j):
            return v[abs(j)] * (1 if j > 0 else -1)

        for a, b in gates:
            v.append(emit("+", get(a), get(b)))
        return [get(j) for j in outputs]

    a = layer(left["gates"], left["outputs"], range(1, 10))
    b = layer(right["gates"], right["outputs"], range(10, 19))
    slots = [emit("*", x, y) for x, y in zip(a, b, strict=True)]
    return dict(ops=ops, outputs=layer(out.gates, out.outputs, slots))


def prune(program, mask):
    outputs = [program["outputs"][i] for i in indices(mask)]
    active = set(map(abs, outputs))
    used = []
    for j, (op, x, y) in reversed(list(enumerate(program["ops"], 19))):
        if j in active:
            active.update((abs(x), abs(y)))
            used.append(j)
    ids = {i: i for i in range(1, 19)}

    def get(x):
        return ids[abs(x)] * (1 if x > 0 else -1)

    ops = []
    for j in reversed(used):
        op, x, y = program["ops"][j - 19]
        ops.append([op, get(x), get(y)])
        ids[j] = 18 + len(ops)
    return dict(ops=ops, outputs=list(map(get, outputs)))


def run(times, inputs):
    t = perf_counter()
    panel = json.loads((ARCHIVE / "compiler.json").read_text())
    rays = [matrix(panel, r) for r in panel["results"]]
    programs = [signed(panel, row) for row in panel["results"]]
    U = p.a.UNIT
    for prog in programs:
        for i in range(9):
            for j in range(9):
                assert p.execute(prog, U[i], U[j]) == [
                    int(i % 3 == j // 3 and i // 3 * 3 + j % 3 == k) for k in range(9)
                ]
    times["rebuild_verify"] = perf_counter() - t
    start = perf_counter()
    prices = [[direct(w, m) for w in rays] for m in range(1, 512)]
    cost = [min(row) for row in prices]
    opt = [sum(1 << j for j, x in enumerate(row) if x == v) for row, v in zip(prices, cost)]
    first = [fixed(z).bit_length() - 1 for z in opt]
    ref = min(range(len(rays)), key=lambda i: sum(row[i] for row in prices))
    common = hit(opt)
    totals = [sum(row) for row in zip(*prices)]
    times["coverage"] = perf_counter() - start
    start = perf_counter()
    levels = {}
    keys = []
    for m in range(1, 512):
        g = profile(rays[ref], m)
        keys.append(tuple(map(sum, g)))
    for k in [0, 1, 2, 3, 9]:
        bins = defaultdict(list)
        for m, key in enumerate(keys):
            bins[len(key), key[:k]].append(m)
        menu = []
        for group in bins.values():
            a = hit([opt[m] for m in group])
            chosen = [next(j for j in a if opt[m] >> j & 1) for m in group]
            menu.append([group, a, chosen])
        levels[k] = dict(
            bins=len(menu),
            any=max(len(r[1]) for r in menu),
            first=max(len(set(first[m] for m in r[0])) for r in menu),
            witness=max(len(r[0]) for r in menu),
            menu=menu,
        )
    times["menus"] = perf_counter() - start
    # Each step changes just one request bit. Time the entire transition
    # from 0, including maintenance of reference intersections.
    seq = [i ^ (i >> 1) for i in range(1, 512)]
    tab = {}
    code = [0] * 512
    parts = {}
    for group, a, picks in levels[3]["menu"]:
        key = (len(keys[group[0]]), keys[group[0]][:3])
        tab[key] = a
        for m, j in zip(group, picks):
            code[m + 1] = a.index(j)

    def by_tables():
        return [first[m - 1] for m in seq]

    def change():
        live = 0
        sums = [0, 0, 0]
        chosen = []
        for m in seq:
            bit = m ^ live
            assert bit.bit_count() == 1
            i = bit.bit_length() - 1
            sign = 1 if bit & m else -1
            base = live & ~bit
            for g in indices((1 << 9) - 1):
                if base >> g & 1:
                    sums[1] += sign * (rays[ref][i] & rays[ref][g]).bit_count()
                    for h in indices(base & ((1 << g) - 1)):
                        sums[2] += sign * (rays[ref][i] & rays[ref][g] & rays[ref][h]).bit_count()
            sums[0] += sign * rays[ref][i].bit_count()
            key = m.bit_count(), tuple(sums[: m.bit_count()])
            chosen.append(tab[key][code[m]])
            live = m
        return chosen

    for name, fn in [("direct", by_tables), ("maintain", change)]:
        durations = []
        for _ in range(21):
            t = perf_counter()
            selected = fn()
            durations.append(perf_counter() - t)
        times[name] = median(durations[1:])
        assert all(opt[m - 1] >> j & 1 for m, j in zip(seq, selected))
        parts[name] = selected
        for m, j in zip(seq, selected):
            prog = prune(programs[j], m)
            assert len(prog["ops"]) == cost[m - 1]
            a, b = tuple(range(-4, 5)), tuple(range(11, 20))
            assert p.execute(prog, a, b) == [
                sum(a[k // 3 * 3 + x] * b[k % 3 + 3 * x] for x in range(3)) for k in indices(m)
            ]
    return dict(
        fixed=[ref, totals[ref]],
        optimal=sum(cost),
        coverage=common,
        levels=levels,
        options=opt,
        per_host=totals,
        selection=parts,
        code=code,
    )

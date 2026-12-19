"""Emit joint input programs for the shared frontier and for all bases on one dot."""

import json
from functools import lru_cache
from itertools import product
from ..fifteen.compiler import sign, x
from ..fifteen.hybrid import execute
from .compiler import XV, UNIT, orient, joint, embed, indices, library


@lru_cache(None)
def prepare(t, rows):
    return joint((t, rows))


@lru_cache(None)
def output(rows):
    return x.synthesize((True, rows))


def build(host, mask, m, choices, lib):
    active, stages = x.sliced(host, m)
    standard = list(zip(UNIT[:3], UNIT[:3]))
    demand = [(host[i][0], host[i][1]) for i in active]
    dots = {}
    for k in indices(m ^ mask):
        dots[k] = []
        for a, b in lib[choices[k]] if k in choices else standard:
            dots[k].append(len(demand))
            demand.append((embed(a[:3], 0, k // 3), embed(b[:3], 1, k % 3)))
    ops = []

    def emit(op, a, b):
        ops.append((op, a, b))
        return 18 + len(ops)

    def stage(p, src):
        env = [0, *src]

        def get(j):
            return env[abs(j)] * (1 if j > 0 else -1)

        for a, b in p["gates"]:
            env.append(emit("+", get(a), get(b)))
        return [get(j) for j in p["outputs"]]

    handles = []
    extra = []
    base = 0
    for axis in (0, 1):
        need = {orient(k[axis]) for k in demand} - set(UNIT)
        core = {orient(k[axis]) for k in demand[: len(active)]} - set(UNIT)
        base += prepare(axis, tuple(sorted(core)))["cost"]
        extra.extend((axis, v) for v in sorted(need - core))
        src = list(range(axis * 9 + 1, axis * 9 + 10))
        rows = tuple(sorted(need))
        values = stage(prepare(axis, rows), src)
        handles.append(dict(zip(UNIT + rows, src + values)))
    added = len(ops) - base
    terms = []
    slots = {}
    for a, b in demand:
        k = orient(a), orient(b)
        if k not in slots:
            slots[k] = emit("*", handles[0][k[0]], handles[1][k[1]])
        terms.append(sign(a) * sign(b) * slots[k])
    out = dict(zip(stages[2][0], stage(output(stages[2][1]), terms[: len(active)]), strict=True))
    for k, (i, j, h) in dots.items():
        out[k] = emit("+", emit("+", terms[i], terms[j]), terms[h])
    r = dict(
        mask=mask,
        core=m,
        choices=choices,
        products=len(slots),
        adds=len(ops) - len(slots),
        new=extra,
        added=added,
        ops=ops,
        outputs=[out[k] for k in indices(mask)],
    )
    for i, j in product(range(9), repeat=2):
        target = [int(i % 3 == j // 3 and i // 3 * 3 + j % 3 == k) for k in indices(mask)]
        if execute(r, UNIT[i], UNIT[j]) != target:
            raise ArithmeticError("units")
    return r


def run(times, inputs):
    panel = json.loads((XV / "compiler.json").read_text())
    lib = panel["bases"]
    hosts, _ = library()
    out = []
    for mask, lines in enumerate(panel["curves"], 1):
        for p, a, lo, hi, h, m, path, saved in lines:
            if not saved:
                continue
            r = build(hosts[h], mask, m, dict(path), lib)
            if (r["products"], r["adds"]) != (p, a):
                raise ArithmeticError("curve")
            out.append(dict(host=h, **r))
    table = []
    for j in range(len(lib)):
        r = build(hosts[1], 503, 375, {7: j}, lib)
        table.append(
            [
                j,
                r["products"],
                r["adds"],
                r["added"],
                len(r["new"]),
                sum(sum(map(abs, w)) == 3 for t, w in r["new"]),
            ]
        )
    pick = max((v for v in table if v[-1]), key=lambda v: (sum(v[4:]) - v[3], -v[1], -v[2]))
    return dict(
        frontier=out, alternatives=table, example=build(hosts[1], 503, 375, {7: pick[0]}, lib)
    )

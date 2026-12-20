"""Signed shears of two ordered output coordinates, with explicit inversion."""

from collections import Counter
from itertools import permutations
from ..twentysix.compiler import (
    blocks,
    partial,
    compile_pair,
    verify,
    live,
    schedule,
    p,
)
from ..twentythree.compiler import compile_slots
from .common import get, XXV


def make(lib, row):
    m, i, j, k = row[:4]
    x = partial(i, lib[i][1], (m ^ (lib[i][0] & lib[j][0])) | k)
    y = partial(j, lib[j][1], m ^ k)
    return compile_pair(x, y, m)


def shears(plan, slots):
    mask = plan["mask"]
    keys = list(p.indices(mask))
    products = len(slots)
    start = next(i for i, t in enumerate(plan["ops"]) if t[0] == "*")
    for i, j in permutations(range(len(keys)), 2):
        x, y = keys[i], keys[j]
        for sign in (-1, 1):
            new = {}
            for pair, h in slots.items():
                w = h.copy()
                w[x] += sign * h[y]
                new[pair] = w
            support = {p.orient(w) for w in new.values() if sum(map(abs, w)) > 1}
            lower = start + products - len(keys) + len(support) + 1
            yield [i, j, sign], lower, new


def run(times, inputs):
    panel = get("compiler", XXV)
    lib = list(blocks())
    hist = Counter()
    ties = []
    tested = []
    for pos, a, b, *_ in get("order"):
        assert a == b
        row = panel["records"][pos]
        base, slots = make(lib, row)
        assert base["adds"] == row[7]
        for t, lower, new in shears(base, slots):
            kind = any(max(map(abs, r)) > 1 for r in new.values())
            hist[row[6], row[7], lower, int(kind)] += 1
            if lower > row[7]:
                continue
            if kind:
                tested.append([pos, t, lower])
                continue
            plan = compile_slots(new, row[0])
            i, j, sign = t
            outs = plan["outputs"]
            plan["ops"].append(["+", outs[i], -sign * outs[j]])
            outs[i] = 18 + len(plan["ops"])
            plan["adds"] += 1
            plan["lower"] += 1
            plan["peak"] = live(plan)
            verify(plan)
            assert plan["lower"] == lower
            if plan["adds"] <= row[7]:
                alt, _ = schedule(plan)
                ties.append([pos, t, plan["adds"], alt["peak"]])
    return dict(hist=sorted(hist.items()), ties=ties, doubles=tested)

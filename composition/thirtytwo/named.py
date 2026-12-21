"""Lift box 125 comparison witnesses to retained named 95-tip trees."""

import json
from collections import defaultdict
from functools import cache
from random import Random

from .larch import A, R, load, read


def regions(folder, box):
    nodes = defaultdict(list)
    for r in read(folder / "regional.tsv"):
        if r["status"] == "keep":
            nodes[r["entry"]].append((int(r["chart"]), int(r["node"])))
    order = iter(read(folder / "regional-inputs.tsv"))
    selected = {}
    for r in read(folder / "regions.tsv"):
        for key in r["regions"].split(","):
            pos = next(order)
            if int(r["box"]) == box:
                selected[int(key, 16)] = nodes[pos["entry"]]
    return selected


def run(times, inputs):
    load()
    from a15_stem_witness import Fitch, constraints, example, hierarchy
    from a15_stem_witness import inputs as panel

    n, cols, boxes, _, cut = panel(
        R / "larch3-r21.e5SIe8JE", R / "larch3-A13-B13.Qmik1IPg/run/all"
    )
    f = Fitch(cols)
    full = (1 << n) - 1
    must, ban = ({m for m in g if m & cut == m} for g in constraints(boxes[125], n))
    parts = hierarchy(n, sorted(must | {full}))
    info = json.loads((inputs / "stems.json").read_text())
    for mode in info:
        pairs = {(i, j) for i, j, *_, q in info[mode][-1]["rows"] if q}
        assert len(pairs) == 146
    keys = {}
    local = None
    for mode in ("reroot", "palette"):
        folder = A / mode
        m = regions(folder, 125)
        if local is None:
            local = m
        for h in m:
            assert set(local[h]) <= set(m[h])
        use = {c for g in local.values() for c, k in g}
        rules = {}
        for r in read(folder / "regional-rules.tsv"):
            j = int(r["chart"])
            if j in use:
                s = r["splits"].split(",")[0]
                rules[j, int(r["node"])] = (
                    int(r["mask"], 16) if s == "-" else tuple(map(int, s.split("/")))
                )
        if mode == "reroot":
            base = rules
        assert base == rules
        for r in read(folder / "pool.tsv"):
            i = int(r["class"])
            if i:
                v = int(r["price"]), int(r["joint_masks"], 16)
                assert keys.setdefault(i, v) == v
    rng = Random(32125)
    sites = sorted(
        {
            s
            for i, j in pairs
            for s in range(len(cols))
            if (keys[i][1] ^ keys[j][1]) >> (4 * s) & 15
        }
    )
    reps = {}
    pairs = sorted(pairs)
    for trial in range(1024):
        col = cols[-1 - sites[trial % len(sites)]] if trial % 5 else None
        named = example(rng, parts, local, rules, cut, col)
        if named & ban:
            continue
        assert must <= named and len(named) == 94 and cut in named
        states = f.leaves.copy()
        for h, children in hierarchy(n, sorted(named | {full})).items():
            if h != full:
                x, y = children
                states[h], _ = f.join(states[x], states[y])
        costs = [
            p + f.empty(states[cut] & k).bit_count() - f.empty(k).bit_count()
            for p, k in map(keys.get, range(1, 19))
        ]
        bits = sum(
            1 << j for j, (u, v) in enumerate(pairs) if costs[u - 1] != costs[v - 1]
        )
        reps.setdefault(bits, [trial, costs, sorted(named)])

    @cache
    def solve(left):
        if not left:
            return ()
        i = left & -left
        return min(((m, *solve(left & ~m)) for m in reps if m & i), key=len)

    # Exact on the generated sample.
    solution = solve((1 << len(pairs)) - 1)
    return dict(
        classes=len(reps),
        named=[reps[q] for q in solution],
        states=solve.cache_info().currsize,
    )

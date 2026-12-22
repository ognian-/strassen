"""Lift box 125 comparison witnesses to retained named 95-tip trees."""

from collections import defaultdict
from .common import get

from ..thirtytwo.larch import A, R, load, read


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


def named(sample=None):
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
    info = get("stems")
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
    from itertools import permutations

    class Canonical:
        def choice(self, seq):
            return min(seq)

        def randrange(self, n):
            return n - 1

    seed = example(Canonical(), parts, local, rules, cut, None)
    children = parts[cut]
    fixed = {h for h in seed if any(h & v == h for v in children)}
    states = f.leaves.copy()
    for h, ch in hierarchy(n, sorted(fixed | {full})).items():
        if h != full:
            a, b = ch
            states[h], _ = f.join(states[a], states[b])
    if sample:
        return sample(children, fixed, states, f, cut, ban, must, keys)
    witnesses = {}
    tried = 0
    for size in range(6):
        for endings in permutations(children, size):
            row = [v for v in children if v not in endings] + list(endings)
            name = set(fixed)
            u = row[0]
            for v in row[1:]:
                states[u | v], _ = f.join(states[u], states[v])
                u |= v
                name.add(u)
            if name & ban:
                continue
            tried += 1
            assert must <= name and len(name) == 94 and u == cut
            costs = [
                p + f.empty(states[cut] & k).bit_count() - f.empty(k).bit_count()
                for p, k in map(keys.get, range(1, 19))
            ]
            winners = tuple(i for i, c in enumerate(costs, 1) if c == min(costs))
            witnesses.setdefault(winners, [tried, costs, sorted(name)])
            if len(witnesses) == 5:
                break
        if len(witnesses) == 5:
            break
    return sorted(witnesses.items())


def run(times, inputs):
    return named()

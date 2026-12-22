"""Lift box 125 comparison witnesses to retained named 95-tip trees."""

from .common import get
from .stems import regions

from ..thirtytwo.larch import A, R, load, read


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
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from subprocess import check_output

    cover = get("closure", inputs)[0]
    sites = cover["sites"]

    def projection(h):
        return sum(
            ((states[h] >> (4 * (len(cols) - t))) & 15) << (4 * i)
            for i, t in enumerate(sites)
        )

    # Only the 67-tip child varies on this projection. Enumerate
    # suffixes of its comb, with fixed regional choices at each pass.
    from itertools import permutations

    big = max(children, key=int.bit_count)
    roots = parts[big]
    variants = {}
    for offset in range(13):

        class Shift(Canonical):
            def choice(self, seq):
                return sorted(seq)[offset % len(seq)]

        seed = example(Shift(), parts, local, rules, cut, None)
        inside = {h for h in seed if any(h & v == h for v in roots)}
        if inside & ban:
            continue
        for h, ch in hierarchy(n, sorted(inside | {full})).items():
            if h != full:
                a, b = ch
                states[h], _ = f.join(states[a], states[b])
        for endings in permutations(roots, 2):
            row = [v for v in roots if v not in endings] + list(endings)
            subtree = set(inside)
            u = row[0]
            for v in row[1:]:
                states[u | v], _ = f.join(states[u], states[v])
                u |= v
                subtree.add(u)
            if not subtree & ban:
                variants.setdefault(projection(big), (subtree, states[big]))
        if len(variants) == 9:
            break
    by = {}
    for h in children:
        if h != big:
            by.setdefault(projection(h), []).append(h)
    txt = [str(len(children)), *[f"1 {projection(h)}" for h in children if h != big]]
    txt.append(" ".join(map(str, [len(variants), *sorted(variants)])))
    assert not by.keys() & variants.keys()
    for z in cover["values"]:
        masks = {s: z >> (4 * i) & 15 for i, s in enumerate(sites)}
        c, h = next(t[2:4] for t in info["reroot"][-1]["rows"] if t[:2] == [3, 9])
        if c + sum(dict(g)[masks[t]] for t, g in h) >= 0:
            txt.append(str(z))
    with TemporaryDirectory() as d:
        exe = Path(d) / "resolve"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).with_name("trace.cpp"),
                "-o",
                exe,
            ]
        )
        lines = check_output([exe], input="\n".join(txt), text=True).splitlines()
    result = {}
    for line in lines:
        z, *path = map(int, line.split())
        stacks = {k: list(v) for k, v in by.items()}
        q = []
        name = {h for h in fixed if h & big != h}
        for t in path:
            if t in variants:
                subtree, states[big] = variants[t]
                name.update(subtree)
                q.append(big)
            elif t:
                q.append(stacks[t].pop())
            else:
                x, y = q.pop(), q.pop()
                states[x | y], _ = f.join(states[x], states[y])
                name.add(x | y)
                q.append(x | y)
        assert q == [cut] and len(name) == 94 and projection(cut) == z and must <= name
        if name & ban:
            continue
        costs = [
            p + f.empty(states[cut] & k).bit_count() - f.empty(k).bit_count()
            for p, k in map(keys.get, range(1, 19))
        ]
        winners = tuple(i for i, c in enumerate(costs, 1) if c == min(costs))
        result.setdefault(winners, [z, costs, sorted(name)])
    return dict(
        children=len(variants), trials=len(lines), examples=sorted(result.items())
    )

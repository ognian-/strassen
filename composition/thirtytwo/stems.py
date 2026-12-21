"""Fitch halfspaces and weighted squared differences on named d6 interiors."""

from collections import Counter
from functools import cache
from itertools import combinations

from .larch import A, R, load, read


def problems(mode):
    from a13_weighted import resolve_banned
    from a15_events_check import Joint, bits, profiles
    from boxes import constraints
    from independent import hierarchy
    from strassen_regions import inputs
    from strassen_regions_check import select

    n, cols, boxes, _, cut = inputs(
        R / "larch3-r21.e5SIe8JE", R / "larch3-A13-B13.Qmik1IPg/run/all"
    )
    folder = A / mode
    keys = {
        int(r["class"]): (int(r["price"]), tuple(int(x, 16) for x in r["joint_masks"]))
        for r in read(folder / "pool.tsv")
        if int(r["class"])
    }
    sites = [
        j + 1
        for j, t in enumerate(zip(*(m for c, m in keys.values())))
        if len(set(t)) > 1
    ]
    expected = {int(r["box"]): int(r["cut_kept"]) for r in read(folder / "regions.tsv")}
    views = profiles(folder, n, cols, sites)
    for box in (3, 6, 125):
        a, b = map(frozenset, constraints(boxes[box], n))
        need, ban = (frozenset(x for x in group if x & cut == x) for group in (a, b))
        parts = hierarchy(n, sorted(need | {(1 << n) - 1}))
        local = {m: views[a, b, m] for m in select(cut, need)}

        def calc(ids, stop=False):
            tree = {
                t: {Joint(cols[sites[i] - 1][t.bit_length()] for i in ids): 1}
                for t in bits(cut)
            }
            for m, ch in parts.items():
                if m & cut != m:
                    continue
                if m == cut and stop:
                    return [tree[x] for x in ch]
                if m in local:
                    h = Counter()
                    for v, w in local[m].items():
                        h[Joint(v[i] for i in ids)] += w
                    tree[m] = h
                elif not any(w & m == m for w in local):
                    excluded = frozenset(
                        x
                        for x in ban
                        if m & x == x and all(x & v in (0, v) for v in ch)
                    )
                    tree[m] = resolve_banned(ch, tree, excluded)
            assert sum(tree[cut].values()) == expected[box]
            return tree[cut]

        yield box, keys, sites, expected[box], calc


def halfspaces(sites, calc):
    vertices = []
    for i, site in enumerate(sites):
        children = calc((i,), True)
        values = {v[0] for g in children for v in g}
        mask = 0
        for v in values:
            mask |= v
        if mask.bit_count() != 2:
            continue
        for sign in [mask & -mask, mask ^ (mask & -mask)]:
            vertices.append([i, sign])

    @cache
    def pairs(i, j):
        return {tuple(v) for group in calc((i, j), True) for v in group}

    edges = []
    for (i, u), (j, v) in combinations(vertices, 2):
        if i == j:
            continue

        def weight(t, c):
            return int(t == c) - int(not (t & c))

        if all(weight(a, u) + weight(b, v) <= 0 for a, b in pairs(i, j)):
            edges.append([sites[i], u, sites[j], v])
    special = [(166, 2), (1125, 8), (1701, 1)]
    joint = calc(tuple(sites.index(s) for s, u in special), True)
    triple = Counter(tuple(sorted(group)) for group in joint)
    return dict(
        binary=len(vertices) // 2,
        projected=sorted(triple.items()),
        edges=edges,
        triangle=all([*x, *y] in edges for x, y in combinations(special, 2)),
        children=len(children),
    )


def solve(case):
    box, keys, sites, N, calc = case
    result = halfspaces(sites, calc)
    table = [{x[0]: w for x, w in calc((j,)).items() if w} for j in range(len(sites))]
    terms = {}
    for i, j in combinations(sorted(keys), 2):
        (c, a), (d, b) = keys[i], keys[j]
        h = {}
        base = c - d
        for k, s in enumerate(sites):
            g = {x: int(not x & a[s - 1]) - int(not x & b[s - 1]) for x in table[k]}
            if len(set(g.values())) > 1:
                h[k] = g
            else:
                base += next(iter(g.values()))
        terms[i, j] = (base, h)
    joints = {}
    todo = (
        sorted(set(t for _, h in terms.values() for t in combinations(h, 2)))
        if box == 125
        else []
    )
    for i, j in todo:
        joints[i, j] = calc((i, j))
        for pos, idx in enumerate((i, j)):
            check = Counter()
            for xy, w in joints[i, j].items():
                check[xy[pos]] += w
            assert check == table[idx]
    details = []
    for (i, j), (c, h) in terms.items():
        linear = sum(w * h[k][x] for k in h for x, w in table[k].items())
        mean = N * c + linear
        second = None
        if box == 125:
            second = (
                N * c * c
                + 2 * c * linear
                + sum(w * h[k][x] ** 2 for k in h for x, w in table[k].items())
            )
            second += 2 * sum(
                w * h[k][x] * h[l][y]
                for k, l in combinations(h, 2)
                for (x, y), w in joints[k, l].items()
            )
            assert second * N >= mean**2
            assert bool(h or c) == bool(second)
        details.append(
            [
                i,
                j,
                c,
                [[sites[k], sorted(z.items())] for k, z in h.items()],
                mean,
                second,
            ]
        )
    return dict(
        box=box,
        mass=N,
        halfspaces=result,
        rows=details,
        joints=[
            [[sites[i], sites[j]], sorted(d.items())] for (i, j), d in joints.items()
        ],
        marginals=[[s, sorted(d.items())] for s, d in zip(sites, table)],
    )


def run(times, inputs):
    load()
    return {
        mode: [solve(case) for case in problems(mode)] for mode in ("reroot", "palette")
    }

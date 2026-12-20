"""Cyclic program reloading with and without the actual ancestral paths."""

from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..twentythree.common_values import a
from ..twentythree.targets import compile_path
from .common import get


def trees(graph, vertices):
    # All rooted spanning trees of the induced graph, including both clade signs.
    arcs = defaultdict(list)
    for x in vertices:
        for m in graph:
            if x & m in (0, m):
                y = a.normalize(16, x ^ m)
                if y in vertices and x < y:
                    arcs[x, y].append(m)
    e = list(arcs)
    assert len(e) in (len(vertices) - 1, len(vertices))
    for skip in range(len(e)) if len(e) == len(vertices) else [-1]:
        left = [k for j, k in enumerate(e) if j != skip]
        order = []
        seen = {0}
        while left:
            edge = next(((x, y) for x, y in left if (x in seen) != (y in seen)), None)
            if not edge:
                break
            left.remove(edge)
            x, y = edge if edge[0] in seen else edge[::-1]
            seen.add(y)
            order.append((x, y, arcs[edge]))
        else:
            for labels in product(*(ms for x, y, ms in order)):
                yield [[x, y, m] for (x, y, _), m in zip(order, labels)]


def optimize(exe, menus):
    ids = {}
    payload = []
    for group in menus:
        payload.append(str(len(group)))
        for key in group:
            payload.append(" ".join(str(ids.setdefault(x, len(ids))) for x in key))
    k = len(menus[0][0])
    data = f"{len(ids)} {k}\n" + "\n".join(payload) + "\n"
    lines = check_output([exe], input=data, text=True).splitlines()
    price, trials, pairs, total, *example = map(int, lines[0].split())
    weights = [list(map(int, line.split())) for line in lines[1:]]
    assert list(map(len, weights)) == list(map(len, menus))
    assert all(sum(w) == total for w in weights)
    z = [set(m[i]) for i, m in zip(example, menus)]
    assert sum(len(v - z[j - 1]) for j, v in enumerate(z)) == price
    return dict(
        cost=price,
        visits=trials,
        pairs=pairs,
        example=example,
        total=total,
        counts=list(map(len, menus)),
        items=len(ids),
        weights=weights,
    )


def solve(exe, f, rows):
    value = [[] for _ in range(4)]
    wire = [[] for _ in range(4)]
    programs = [[] for _ in range(4)]
    counts = Counter()
    for m, vs in rows:
        counts[m] += 1
        for i, g in enumerate(f["graphs"]):
            if not m >> i & 1:
                continue
            value[i].append(vs[1:])
            assert vs[0] == 0
            start = len(programs[i])
            for path in trees(g, set(vs)):
                anc = {0: ()}
                for x, y, label in path:
                    anc[y] = (anc[x], x, y, label)
                key = tuple(anc[y] for y in vs[1:])
                wire[i].append(key)
                programs[i].append(path)
            assert len(programs[i]) > start
    v = optimize(exe, value)
    w = optimize(exe, wire)
    assert v["cost"] <= w["cost"]
    v.pop("weights")
    used = []
    for i, group in enumerate(programs):
        used.append([])
        for j, n in enumerate(w["weights"][i]):
            if not n:
                continue
            path = group[j]
            _, _, vals = compile_path(f["graphs"][i], path)
            assert {f["p"], f["q"], f["z"]} <= vals.keys()
            # A corner program can be regenerated from its sorted set index.
            used[i].append(
                [
                    j,
                    n,
                    [y for x, y, m in path],
                    [x for x, y, m in path],
                    [m for x, y, m in path],
                ]
            )
    w.pop("weights")
    return dict(
        z=f["z"],
        k=f["subsets"][0][1],
        common=f["subsets"][-1][1],
        counts=counts,
        values=v,
        wire=w,
        programs=used,
    )


def run(times, inputs):
    panel = get("rotations")
    p, q, g = [panel[0][k] for k in ("p", "q", "graphs")]
    data = [p, q, *(r["z"] for r in panel)]
    for h in g:
        data.extend([len(h), *h])
    sets = [[] for _ in panel]
    with TemporaryDirectory() as d:
        path = Path(__file__).parent
        exe = a.build(d, "rotations", path)
        for line in check_output(
            [exe], input=" ".join(map(str, data)), text=True
        ).splitlines():
            j, m, *v = map(int, line.split())
            sets[j].append((m, v))
        turn = a.build(d, "turn", path)
        out = []
        for f, group, old in zip(panel, sets, get("common_values"), strict=True):
            r = solve(turn, f, group)
            for m, n, _ in old["cases"]:
                assert sum(v for t, v in r["counts"].items() if t & m == m) == n
            out.append(r)
        return out

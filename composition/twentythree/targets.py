"""Compile every subset tree and carry two conditional codes around each square."""

import json
from functools import cache
from itertools import permutations
from time import perf_counter

from ..twentytwo.targets import linear, normalize, rank, recode, relabel, transfer


def address_order(graph):
    # Larger clades first, original coordinate as tie breaker on sibling leaves.
    order = sorted(graph, key=lambda s: (-s.bit_count(), s))
    leaves = sorted(range(16), key=lambda j: tuple(-((s >> j) & 1) for s in order))
    return tuple(leaves.index(j) for j in range(16))


def permute(p, v):
    return normalize(16, relabel(p, v))


def signs(mask):
    return tuple(1 - 2 * (mask >> i & 1) for i in range(16))


def compile_path(graph, path):
    """Integer vectors in half units for move wires, standard units for clades."""
    sums = {1 << i: tuple(int(j == i) for j in range(16)) for i in range(16)}
    nodes = []
    for s in sorted([*graph, 65535], key=int.bit_count):
        if s in sums:
            continue
        a = max((x for x in sums if x & s == x), key=int.bit_count)
        b = s ^ a
        sums[s] = tuple(u + v for u, v in zip(sums[a], sums[b], strict=True))
        assert sums[s] == tuple(s >> i & 1 for i in range(16))
        nodes.append([s, a, b])
    assert len(nodes) == 15
    wires = {0: sums[65535]}
    compiled = []
    for x, y, m in path:
        assert m in graph and y not in wires and (x & m) in (0, m)
        k = 1 if x & m else -1
        raw = tuple(a + 2 * k * b for a, b in zip(wires[x], sums[m]))
        wires[y] = tuple(raw[-1] * v for v in raw)
        assert wires[y] == signs(y)
        compiled.append([x, y, m, k, raw[-1]])
    return nodes, compiled, wires


def transport(graph, path, p):
    return compile_path(
        [relabel(p, s) for s in graph],
        [(permute(p, x), permute(p, y), relabel(p, m)) for x, y, m in path],
    )


@cache
def table(a, b, p):
    """Charge a full lookup generator separately from applying one code."""
    u, v = permute(p, a), permute(p, b)
    cols = transfer(a ^ b, p)
    t = []
    xors = 0
    for i in range(2450):
        old = rank.decode(a, b, i)
        new = permute(p, old)
        j = rank.encode(u, v, new)
        assert rank.decode(u, v, j) == new
        t.append(j)
        msg = linear.encode(a, b, old)
        xors += max(0, msg.bit_count() - 1)
        out = recode(cols, msg)
        assert linear.decode(u, v, out) == new
    assert len(set(t)) == 2450
    start = t[0]
    affine = [t[1 << i] ^ start for i in range(12)]
    fail = next(
        (
            [i, y, start ^ recode(affine, i)]
            for i, y in enumerate(t)
            if start ^ recode(affine, i) != y
        ),
        None,
    )
    return t, cols, xors, fail


def walk(order, places):
    targets = tuple(permute(places[0], x) for x in order)
    trace = []
    composition = list(range(2450))
    columns = [1 << i for i in range(13)]
    for p, q in zip(places, places[1:]):
        step = tuple(q[p.index(j)] for j in range(16))
        a, b, c = targets
        t, cols, xors, fail = table(a, b, step)
        num, msg = rank.encode(a, b, c), linear.encode(a, b, c)
        targets = tuple(permute(step, v) for v in targets)
        u, v, w = targets
        assert rank.decode(u, v, t[num]) == linear.decode(u, v, recode(cols, msg)) == w
        assert tuple(permute(q, x) for x in order) == targets
        composition = [t[i] for i in composition]
        columns = [recode(cols, i) for i in columns]
        trace.append([num, msg, t[num], recode(cols, msg), xors, fail, cols])
    assert composition == list(range(2450)) and columns == [1 << i for i in range(13)]
    return trace


def compare(old, new):
    a, one, _ = old
    b, two, _ = new
    # Compare in the physical coordinate system after undoing address changes.
    clade = set(x for x, _, _ in b) - set(x for x, _, _ in a)
    available = {y for x, y, *_ in one}
    kept = {0}
    for x, y, m, k, z in two:
        if x in kept and [x, y, m, k, z] in one:
            kept.add(y)
    return [len(clade), sum(y not in available for x, y, *_ in two), len(two) + 1 - len(kept)]


def run(times, inputs):
    begin = perf_counter()
    faces = json.loads((inputs / "rotations.json").read_text())
    rows = []
    tcode = 0
    for f in faces:
        base = (f["p"], f["q"], f["z"])
        graphs = f["graphs"]
        places = [address_order(g) for g in graphs]
        places.append(places[0])
        steps = []
        before = perf_counter()
        for order in permutations(base):
            steps.append([order, walk(order, places)])
        tcode += perf_counter() - before
        programs = {}
        local = []
        for mask, cost, path in f["subsets"]:
            assert len(path) == cost
            checks = 0
            for i, g in enumerate(graphs):
                if not (mask >> i & 1):
                    continue
                programs[mask, i] = compile_path(g, path)
                p = places[i]
                _, _, wires = transport(g, path, p)
                for order in permutations(base):
                    for edits in range(8):
                        for h, v in enumerate(order):
                            raw = relabel(p, v) ^ (65535 if edits >> h & 1 else 0)
                            canonical = normalize(16, raw)
                            orient = -1 if raw >> 15 else 1
                            assert tuple(orient * x for x in wires[canonical]) == signs(raw)
                        checks += 1
            local.append([mask, cost, 15 + cost, checks])
        turns = []
        for i in range(4):
            j = (i + 1) % 4
            single = compare(programs[1 << i, i], programs[1 << j, j])
            union = compare(programs[15, i], programs[15, j])
            assert union == [1, 0, 0]
            choices = [
                (compare(programs[a, i], programs[b, j]), a, b)
                for a in range(1, 16)
                if a >> i & 1
                for b in range(1, 16)
                if b >> j & 1
            ]
            turns.append([single, union, min(choices)])
        rows.append(dict(z=base[2], places=places, paths=local, transports=steps, turns=turns))
    times["code"] = tcode
    times["trees"] = perf_counter() - begin - tcode
    return dict(
        rows=rows, rank=[12, 2450 * 12], linear=[13, 13**2], tables=table.cache_info().currsize
    )

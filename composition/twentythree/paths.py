"""Planar reflection and section change before imposing the actual attachments."""

import json
from collections import Counter, defaultdict
from itertools import pairwise
from math import gcd
from time import perf_counter

from ..campaign22 import ARCHIVE
from ..twentytwo import paths as old
from ..twentytwo.paths import flow, replace, span_of, vii, word


def compose(left, right):
    return [replace(w, left) for w in right]


def identity(n):
    return [(i,) for i in range(1, n + 1)]


def verify_maps(maps):
    r, s, t, z = maps
    I = identity(len(r))
    if compose(r, r) != I or compose(t, t) != I or compose(z, s) != I or compose(s, z) != I:
        raise ArithmeticError("inverse on words")
    if compose(s, r) != compose(t, s):
        raise ArithmeticError("reflection square")


def transpose(images):
    ans = [{} for _ in images]
    for j, w in enumerate(images, 1):
        for i, k in flow(w).items():
            ans[i - 1][j] = k
    return ans


def move(m, v):
    result = Counter()
    for i, x in v.items():
        for j, y in m[i - 1].items():
            result[j] += x * y
    return {i: x for i, x in result.items() if x}


def rank(rows):
    # Choose the sparsest remaining coordinate, then its shortest row.
    # This avoids large intermediate rational denominators on the full
    # square panel. Each affected row is primitive after the pivot.
    entries = [r.copy() for r in rows if r]
    index = defaultdict(set)
    for i, r in enumerate(entries):
        for j in r:
            index[j].add(i)
    total = 0
    while index:
        j = min(index, key=lambda t: len(index[t]))
        i = min(index[j], key=lambda t: (len(entries[t]), abs(entries[t][j])))
        pivot = entries[i]
        total += 1
        for h in pivot:
            index[h].remove(i)
        for k in index[j].copy():
            r = entries[k]
            a, b = pivot[j], r[j]
            if a != 1:
                for h in r:
                    r[h] *= a
            for h, x in pivot.items():
                t = r.get(h, 0) - b * x
                if t:
                    if h not in r:
                        index[h].add(k)
                    r[h] = t
                else:
                    index[h].remove(k)
                    del r[h]
            d = gcd(*r.values())
            if d > 1:
                for h in r:
                    r[h] //= d
        for h in pivot:
            if not index[h]:
                del index[h]
    return total


def leakage(source, other, maps):
    # Four edges of the commutative diagram and the two orders around it.
    a, b = map(lambda x: list(map(flow, x)), (source, other))
    spaces = [rank(a), rank(b)]
    if spaces[0] != spaces[1]:
        raise ArithmeticError("rank")
    singles = []
    for i, op in enumerate(maps):
        start = i // 2
        end = start ^ (i % 2)
        dual = transpose(op)
        augmented = rank((a, b)[start] + [move(dual, v) for v in (a, b)[end]])
        singles.append(augmented - spaces[start])
        F = list(map(flow, op))
        if rank((a, b)[end] + [move(F, v) for v in (a, b)[start]]) != spaces[end]:
            raise ArithmeticError("boundary map")
    orders = []
    for order in ((0, 1, 2, 3), (1, 2, 3, 0)):
        current = identity(len(maps[0]))
        augmented = a.copy()
        prior = spaces[0]
        prefix = []
        for i in order:
            current = compose(maps[i], current)
            dual = transpose(current)
            end = (i // 2) ^ (i % 2)
            augmented.extend(move(dual, v) for v in (a, b)[end])
            updated = rank(augmented)
            prefix.append([updated - prior, updated - spaces[0]])
            prior = updated
        if current != identity(len(current)):
            raise ArithmeticError("loop")
        orders.append(prefix)
    return dict(rank=spaces[0], harmonic=len(maps[0]) - spaces[0], single=singles, prefix=orders)


def reflect(tree):
    return 7 - tree if isinstance(tree, int) else (reflect(tree[1]), reflect(tree[0]))


def reader(edges):
    labels = {e: i + 1 for i, e in enumerate(edges)}
    return lambda path: word.reduce_word(
        (1 if i < j else -1) * labels[e]
        for i, j in pairwise(path)
        if (e := (min(i, j), max(i, j))) in labels
    )


def geometry():
    prior, records, marks = old.rotations()
    shapes = vii.planar(0, 8)
    ids = {t: i for i, t in enumerate(shapes)}
    M = [ids[reflect(t)] for t in shapes]
    neighbors = [{ids[q] for q in vii.rotations(t)} for t in shapes]
    edges = {(i, j) for i, a in enumerate(neighbors) for j in a if i < j}
    flip = lambda w: tuple(M[v] for v in w)
    if {tuple(sorted(flip(e))) for e in edges} != edges or any(M[M[i]] != i for i in range(len(M))):
        raise ArithmeticError("graph symmetry")
    C = [tuple(e) for e in prior["chords"]]
    tree = edges - set(C)
    oldpaths = {0: (0,)}
    queue = [0]
    for i in queue:
        for j in sorted(neighbors[i]):
            if j not in oldpaths:
                oldpaths[j] = oldpaths[i] + (j,)
                queue.append(j)
    if {tuple(sorted(w[-2:])) for w in oldpaths.values() if len(w) > 1} != tree:
        raise ArithmeticError("old section")
    newpaths = {M[v]: flip(w) for v, w in oldpaths.items()}
    if newpaths[0] != oldpaths[M[0]][::-1]:
        raise ArithmeticError("basepoint connector")
    D = sorted(tuple(sorted(flip(e))) for e in C)
    read, other, full = reader(C), reader(D), reader(sorted(edges))

    def loop(e, paths):
        a, b = e
        return paths[a] + paths[b][::-1]

    generators = [loop(e, oldpaths) for e in C]
    new = [loop(e, newpaths) for e in D]
    maps = [
        [read(flip(w)) for w in generators],
        [other(w) for w in generators],
        [other(flip(w)) for w in new],
        [read(w) for w in new],
    ]
    verify_maps(maps)
    r, s, _, _ = maps
    direct = compose(s, r)
    if direct != [other(flip(w)) for w in generators] or any(len(w) != 1 for w in direct):
        raise ArithmeticError("signed chord permutation")
    # Full edge metric. Images of all fundamental cycles expand to the
    # actual reflected cycle, or to the original under a section change.
    for i, op in enumerate(maps):
        domain = (generators, new)[i // 2]
        target = (generators, new)[(i // 2) ^ (i % 2)]
        expansion = [flow(full(e)) for e in target]
        for g, v in zip(domain, op, strict=True):
            if move(expansion, flow(v)) != flow(full(g if i % 2 else flip(g))):
                raise ArithmeticError("cycle metric")

    def cycle_key(w):
        j = w.index(min(w))
        v = w[j:] + w[:j]
        return min(v, v[:1] + v[:0:-1])

    widths = {v: h for h, v, _ in records}
    row = []
    for h, v, b in records:
        if widths[cycle_key(flip(v))] != h:
            raise ArithmeticError("width")
        for i, op in enumerate(maps):
            root = (oldpaths, newpaths)[i // 2][v[0]]
            path = root + v[1:] + root[::-1]
            ds = (read, other)[i // 2]
            dt = (read, other)[(i // 2) ^ (i % 2)]
            if replace(ds(path), op) != dt(path if i % 2 else flip(path)):
                raise ArithmeticError("based attachment")
        row.append((h, len(v), b, other(v + (v[0],))))
    actual = []
    for rec, label in zip(prior["marked"], marks, strict=True):
        base = (0,) + tuple(y for x, y in rec["stem"])
        path = base + tuple(rec["loop"])[1:] + base[::-1]
        images = [read(path), read(flip(path)), other(path), other(flip(path))]
        if images != [label, replace(label, r), replace(label, s), replace(label, direct)]:
            raise ArithmeticError("word tracking")
        actual.append(images)
    return dict(
        chords=[C, D],
        mirror=M,
        connector=oldpaths[M[0]],
        edges=len(edges),
        maps=maps,
        marked=actual,
    ), row


def digit_action(d, graph):
    n = d["centre"]
    names = {}
    pair = {}
    first = {}
    last = {}
    for z, edges in sorted(graph.items()):
        vertices = sorted({a for e in edges for a in e})
        first[z] = vertices[0]
        last[z] = max(a for a, b in edges) if len(edges) > 1 else vertices[-1]
        for a, b in sorted(edges):
            pair[z, a] = b
            pair[z, b] = a
        names[z] = vertices

    def labels(roots):
        return [(z, a) for z, v in names.items() for a in v if a != roots[z]]

    def symbol(ids, z, a):
        return (ids[z, a],) if (z, a) in ids else ()

    def operation(src, dst, swap):
        ids = {q: i for i, q in enumerate(labels(dst), 1)}

        def image(z, a):
            return symbol(ids, z, pair[z, a] if swap else a)

        return [image(z, a) + word.inverse(image(z, src[z])) for z, a in labels(src)]

    maps = [
        operation(a, b, m)
        for a, b, m in ((first, first, 1), (first, last, 0), (last, last, 1), (last, first, 0))
    ]
    verify_maps(maps)
    relations = []
    rows = []
    for root in (first, last):
        ids = {q: i for i, q in enumerate(labels(root), 1)}
        relations.append(
            [
                symbol(ids, z, a) + word.inverse(symbol(ids, z, b))
                for z, h in sorted(graph.items())
                for a, b in sorted(h)
            ]
        )
        loops = [(n, a, z, root[z], n) for z, a in labels(root)]
        rows.append([r for b in old.u.BASES for r in old.u.observe(loops, b)])
    if len(names) != len(graph) or d["cycle_coordinates"] != len(maps[0]):
        raise ArithmeticError("digit graph")
    for i, op in enumerate(maps):
        a = i // 2
        b = a ^ (i % 2)
        if [replace(w, op) for w in relations[a]] != [
            w if i % 2 else word.inverse(w) for w in relations[b]
        ]:
            raise ArithmeticError("squares")
        for v, h in zip(rows[a], rows[b], strict=True):
            if tuple(sum((1 if j > 0 else -1) * h[abs(j) - 1] for j in w) for w in op) != v:
                raise ArithmeticError("readings")
    # Project actual images to one route per square, and compare the old
    # and the rebased Nielsen words. These are ordered checks.
    oldwords = []
    projections = []
    for root, loops in ((first, d["old"]), (last, d["new"])):
        ids = {(z, a): j for j, (_, a, z, b, _) in enumerate(loops, 1)}
        projections.append([symbol(ids, z, min(a, pair[z, a])) for z, a in labels(root)])
    for gluing, pre, post in zip(d["gluing"], d["old_kernel"][:14], d["moved"][:14], strict=True):
        raw = tuple((1 if i > 0 else -1) * (abs(i) - 859) for i in gluing if abs(i) > 859)
        oldwords.append(raw)
        for w, fr, expected in (
            (raw, 0, pre),
            (replace(raw, maps[0]), 0, pre),
            (replace(raw, maps[1]), 1, post),
            (replace(raw, compose(maps[1], maps[0])), 1, post),
        ):
            if replace(w, projections[fr]) != tuple(expected):
                raise ArithmeticError("digit word")
    return maps, relations, oldwords, len(rows[0]), len(names)


def shift(w):
    return tuple(i + 859 if i > 0 else i - 859 for i in w)


def run(times, inputs):
    begin = perf_counter()
    prev = json.loads((ARCHIVE / "paths.json").read_text())
    geom, row = geometry()
    if [list(v[0]) for v in geom["marked"]] != prev["rotations"]:
        raise ArithmeticError("prior marks")
    stages = []
    for d in (4, 5, 0):
        for width in range(3, 9):
            chosen = [v for v in row if v[0] <= width and (not d or v[1] == d)]
            a = [v[2] for v in chosen]
            b = [v[3] for v in chosen]
            data = leakage(a, b, geom["maps"])
            stages.append([d, width, len(a), data])
    times["rotation"] = perf_counter() - begin
    begin = perf_counter()
    oldgraph = old.x.extract(json.loads((old.x.NINE / "geometry.json").read_text())["full"])
    new = old.x.extract(json.loads((ARCHIVE / "faces.json").read_text())["charts"])
    digits = []
    for d in prev["digits"]:
        n = d["centre"]
        graph = (oldgraph if n in oldgraph else new)[n]
        maps, relations, words, duals, roots = digit_action(d, graph)
        checks = leakage(*relations, maps)
        joined = [p + [shift(w) for w in q] for p, q in zip(geom["maps"], maps)]
        verify_maps(joined)
        moved = [replace(v, maps[1]) for v in words]
        gluing = []
        for raw, rebased, mark, stored in zip(
            words, moved, geom["marked"], d["gluing"], strict=True
        ):
            glued = [shift(raw) + word.inverse(mark[0]), shift(rebased) + word.inverse(mark[2])]
            if list(glued[0]) != stored:
                raise ArithmeticError("literal attachment")
            if replace(glued[0], joined[1]) != glued[1]:
                raise ArithmeticError("section on gluing")
            gluing.append(glued)
        # Reflection need not preserve the *same* marked attachments.
        # Transport them literally before imposing the target relations.
        tests = []
        for width in (7, 8):
            A = (
                [v[2] for v in row if v[0] <= width]
                + [shift(w) for w in relations[0]]
                + [x for x, y in gluing]
            )
            space = span_of(map(flow, A))
            for j in (0, 1):
                op = joined[j]
                H = [replace(w, op) for w in A]
                target = span_of(map(flow, H))
                if len(space) != len(target):
                    raise ArithmeticError("glued rank")
                dual = transpose(op)
                delta = rank(list(map(flow, A)) + [move(dual, flow(w)) for w in H]) - len(space)
                missed = (
                    sum(len(span_of([flow(w)], space)) != len(space) for w in H[-14:])
                    if j == 0
                    else None
                )
                tests.append([width, j, len(op) - len(space), delta, missed])
        digits.append(
            dict(
                centre=n,
                roots=roots,
                duals=duals,
                count=len(maps[0]),
                squares=len(relations[0]),
                leak=checks,
                gluing=tests,
            )
        )
    times["digits"] = perf_counter() - begin
    return dict(geometry=geom, stages=stages, digits=digits)

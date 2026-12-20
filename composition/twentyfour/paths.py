"""Escaping gluing words under a change of attachment, section and metric."""

import json
from collections import Counter
from itertools import combinations, pairwise
from time import perf_counter

from ..campaign22 import ARCHIVE as XXII
from ..campaign23 import ARCHIVE
from ..twentythree import paths as old
from ..twentythree.paths import (
    compose,
    flow,
    move,
    rank,
    replace,
    shift,
    transpose,
    vii,
    word,
)

# Prefix labels are I,R,S,SR expressed as reconstruction paths.
ORDERS = ((1, 3, 2, 0), (2, 3, 1, 0))


def grid(geom):
    # World coordinates are N0,N1,E0,E1,S1,S0,W1,W0. Cells follow
    # the clockwise order NW,NE,SE,SW. Reflection reverses the order of the eight leaves.
    cells = [0, 1, 1, 2, 2, 3, 3, 0]
    transpose_cell = (0, 3, 2, 1)
    if [transpose_cell[j] for j in cells] != cells[::-1]:
        raise ArithmeticError("grid reflection")
    trees = vii.planar(0, 8)
    oldtree = geom["mirror"]
    clades = [set(vii.p.clades(t)) for t in trees]

    def mixed(clade, bits):
        return bool(clade & bits and clade & ~bits)

    prior = old.old.rotations()[0]
    tests = []
    for chosen in combinations(range(4), 2):
        bits = sum(1 << j for j, c in enumerate(cells) if c in chosen)
        other = sum(1 << j for j, c in enumerate(cells) if transpose_cell[c] in chosen)
        turn_bits = sum(1 << j for j, c in enumerate(cells) if (c - 1) % 4 in chosen)

        def rotate(x):
            return ((x << 2) & 255) | (x >> 6)

        if rotate(bits) != turn_bits:
            raise ArithmeticError("quarter turn")
        cost = [sum(mixed(c, bits) for c in y) for y in clades]
        co_rotated = [sum(mixed(rotate(c), turn_bits) for c in y) for y in clades]
        if cost != co_rotated:
            raise ArithmeticError("rotated labels")
        turned = [sum(mixed(c, turn_bits) for c in y) for y in clades]
        mirrored = [sum(mixed(c, other) for c in y) for y in clades]
        if cost != [mirrored[j] for j in oldtree]:
            raise ArithmeticError("labelled tree")

        def changed(a, b, m):
            return sum(mixed(x, m) for x in clades[a] ^ clades[b])

        charges = []
        for j, (a, b) in enumerate(geom["chords"][0]):
            left = changed(a, b, bits)
            if left != changed(oldtree[a], oldtree[b], other):
                raise ArithmeticError("marked chord")
            charges.append(left)
        # Compare actual cyclic walks, including the tree edges lost when
        # contracting the section. A connector followed backwards is charged.
        walks = []
        for mark in prior["marked"]:
            root = (0,) + tuple(y for x, y in mark["stem"])
            path = root + tuple(mark["loop"])[1:] + root[::-1]
            amount = sum(changed(a, b, bits) for a, b in pairwise(path))
            mapped = sum(changed(oldtree[a], oldtree[b], other) for a, b in pairwise(path))
            if amount != mapped:
                raise ArithmeticError("actual path")
            walks.append(amount)
        tests.append(
            dict(
                cells=chosen,
                bits=bits,
                other=other,
                turn=turn_bits,
                turn_changes=sum(a != b for a, b in zip(cost, turned)),
                shapes=sorted(Counter(cost).items()),
                walks=walks,
                chords=sum(charges),
            )
        )
    return tests


def stage(geom, row, d, graph, width):
    maps, relations, words, duals, roots = old.digit_action(d, graph)
    all_maps = [op + [shift(w) for w in more] for op, more in zip(geom["maps"], maps)]
    old.verify_maps(all_maps)
    r, s, t, z = all_maps
    ops = [old.identity(len(r)), r, s, compose(s, r)]
    inv = [ops[0], r, z, compose(r, z)]
    if ops[3] != compose(t, s):
        raise ArithmeticError("commuting square")
    for a, b in zip(ops, inv):
        if compose(a, b) != ops[0] or compose(b, a) != ops[0]:
            raise ArithmeticError("transported metric")
    glued = [shift(w) + word.inverse(mark[0]) for w, mark in zip(words, geom["marked"])]
    if list(map(list, glued)) != d["gluing"]:
        raise ArithmeticError("old words")
    fixed = [v[2] for v in row if v[0] <= width] + [shift(w) for w in relations[0]]
    source = list(map(flow, fixed + glued))
    base = len(old.span_of(source))
    mirrored = [replace(w, r) for w in glued]
    space = old.span_of(source)

    def excess(v):
        return len(old.span_of(list(map(flow, v)), space)) - base

    escapes = [i for i, w in enumerate(mirrored) if excess([w])]
    if width == 7 and len(escapes) != 2 or width == 8 and escapes:
        raise ArithmeticError("XXIII")
    changed = escapes if width == 7 else [12, 13]
    mixed = []
    for m in range(4):
        mixed.append(
            [
                mirrored[i] if i in changed and m >> changed.index(i) & 1 else w
                for i, w in enumerate(glued)
            ]
        )
    # In each frame F is common to all substitutions and reflections.
    # Check that every reflected face still belongs to this part alone.
    fspace = old.span_of(map(flow, fixed))
    if len(old.span_of([flow(replace(w, r)) for w in fixed], fspace)) != len(fspace):
        raise ArithmeticError("faces invariant")
    # Verify a section reconstruction of each attachment, and independent
    # geometry of both routes for the two exceptional words.
    prefixes = []
    dual = [transpose(v) for v in ops]
    for k in range(4):
        section = ops[k & 2]
        fixed_section = [replace(w, section) for w in fixed]
        exact = [replace(w, ops[k]) for w in glued]
        sections = [[replace(w, section) for w in panel] for panel in mixed] + [exact]
        tests = []
        direct_back = list(map(flow, inv[k]))
        for target in sections:
            back = [replace(w, inv[k]) for w in target]
            if any(replace(w, ops[k]) != v for w, v in zip(back, target)):
                raise ArithmeticError("word replay")
            outside = [i + 1 for i, w in enumerate(back) if excess([w])]
            # G'=(P^-1)^t P^-1, hence P^t G' B=P^-1 B. Verify the
            # identity on actual signed flows, including nonempty tails.
            invdual = transpose(inv[k])
            for w, x in zip(target, back):
                if move(direct_back, flow(w)) != flow(x):
                    raise ArithmeticError("inverse on columns")
                y = move(dual[k], move(invdual, flow(x)))
                if y != flow(x):
                    raise ArithmeticError("metric")
            differences = [i + 1 for i, (a, b) in enumerate(zip(exact, target)) if a != b]
            tests.append((outside, differences, back, target))
        # Move only the two actual escaped attachments when the
        # prefix is reflected. This leaves twelve words stale but filled.
        tests.append(tests[3 if k & 1 else 0])
        prefixes.append((fixed_section, tests))

    # Count ranks by adding the two optional target relators to the fixed
    # system. All targets have fourteen independent marked digit components.
    def report(order):
        joint = source.copy()
        pulled = [[] for i in range(6)]
        back = [[] for i in range(6)]
        rows = []
        for k in order[:-1]:
            fixed_section, tests = prefixes[k]
            common = [move(dual[k], flow(w)) for w in fixed_section]
            joint.extend(common)
            cases = []
            for i, (outside, different, x, y) in enumerate(tests):
                turns = [move(dual[k], flow(w)) for w in y]
                pulled[i].extend(turns)
                back[i].extend(x)
                current = excess(x)
                cumulative = excess(back[i])
                ordinary = rank(joint + pulled[i]) - base
                cases.append([outside, different, current, cumulative, ordinary])
            rows.append([k, cases])
        # Return to the original attachment. The last prefix contributes
        # only source rows already present in all intersections.
        return rows

    records = [report(seq) for seq in ORDERS]
    extra = [[j + 1, geom["marked"][j], glued[j], mirrored[j]] for j in escapes]
    return dict(
        width=width, dimension=len(r), harmonic=len(r) - base, escaping=extra, steps=records
    )


def run(times, inputs):
    started = perf_counter()
    prev = json.loads((XXII / "paths.json").read_text())
    geom, row = old.geometry()
    if json.loads(json.dumps(geom)) != json.loads((ARCHIVE / "paths.json").read_text())["geometry"]:
        raise ArithmeticError("rotation replay")
    control = grid(geom)
    times["geometry"] = perf_counter() - started
    started = perf_counter()
    data = []
    oldgraph = old.old.x.extract(json.loads((old.old.x.NINE / "geometry.json").read_text())["full"])
    new = old.old.x.extract(json.loads((XXII / "faces.json").read_text())["charts"])
    for d in prev["digits"]:
        n = d["centre"]
        graph = (oldgraph if n in oldgraph else new)[n]
        records = [stage(geom, row, d, graph, k) for k in (7, 8)]
        data.append([n, records])
    times["paths"] = perf_counter() - started
    return dict(grid=control, order=ORDERS, paths=data)

"""Transport obstruction readings between mod-four presentations."""

import json
from collections import deque
from itertools import permutations

from ..campaign7 import ARCHIVE
from ..geometry import atom_mask, basis, indices
from ..seven.fibres import (
    SHAPE,
    bits,
    canonical,
    digit,
    fibres,
    minimum_recipes,
    neighbours,
    pack,
    witness,
)


def binary(row):
    return tuple(tuple(sum((x & 1) << j for j, x in enumerate(v)) for v in term) for term in row)


def linear(a, b):
    # A full rank list fixes a linear map uniquely, when one exists.
    table = {0: 0}
    for x, y in zip(a, b):
        if x in table:
            if table[x] != y:
                return
        else:
            table.update({i ^ x: v ^ y for i, v in table.items()})
    if len(table) != 16 or len(set(table.values())) != 16:
        raise ArithmeticError("rank")
    return tuple(table[i] for i in range(16))


def mappings(a, b):
    for order in permutations(range(len(a))):
        g = tuple(linear(x, y) for x, y in zip(zip(*a), zip(*(b[i] for i in order))))
        if all(g):
            yield order, g


def action(g):
    return tuple(
        atom_mask(SHAPE, (g[0][1 << (i // 16)], g[1][1 << (i // 4 % 4)], g[2][1 << (i % 4)]))
        for i in range(64)
    )


def apply(g, x):
    y = 0
    for i in indices(x):
        y ^= g[i]
    return y


def reduce(x, space):
    for y in space:
        x = min(x, x ^ y)
    return x


def load_fibre(t):
    target = bits(SHAPE, t)
    groups, _ = fibres(tuple(minimum_recipes(SHAPE, t, 5)), target, 2)
    rows = [canonical(r) for _, g in groups for r in g]
    systems = [digit(SHAPE, r, target, precision=2) for r in rows]
    adj = [sorted({rows.index(x) for x in neighbours(r)}) for r in rows]
    if any(i not in adj[j] or i == j for i, nbrs in enumerate(adj) for j in nbrs):
        raise ArithmeticError("undirected graph")
    return rows, systems, adj


def trials():
    for trial, rec in json.loads((ARCHIVE / "contact.json").read_text()).items():
        if rec["probe"] is None:
            yield trial, rec["tensor"]


def kernel(rows):
    echelon = sorted(basis(rows))
    pivots = {x.bit_length() - 1 for x in echelon}
    result = []
    for j in range(64):
        if j not in pivots:
            x = 1 << j
            for r in echelon:
                if (r & x).bit_count() % 2:
                    x |= 1 << (r.bit_length() - 1)
            result.append(x)
    return result


def complement(common, vectors):
    current = list(common)
    for v in vectors:
        if len(basis(current + [v])) > len(current):
            current.append(v)
    return current[len(common) :]


def pair(b, x):
    return (b & x).bit_count() % 2


def align(vectors, b, anchor=None):
    v = list(vectors)
    if anchor is None:
        anchor = next((x for x in v if pair(b, x)), None)
        if anchor is None:
            return v
        v.remove(anchor)
        return [anchor] + align(v, b, anchor)
    return [x ^ anchor if pair(b, x) else x for x in v]


def mapper(src, dst):
    pivots = {}
    for x, y in zip(src, dst, strict=True):
        while x:
            k = x.bit_length()
            if k not in pivots:
                pivots[k] = x, y
                break
            a, b = pivots[k]
            x ^= a
            y ^= b
        if not x:
            raise ArithmeticError("dependent source")

    def move(x):
        y = 0
        while x:
            a, b = pivots[x.bit_length()]
            x ^= a
            y ^= b
        return y

    return move


def frames(common, inter, residual):
    """Trivialize the pair intersections as two axes and their diagonal."""
    if len(common) != 10:
        raise ArithmeticError("shared kernel")

    def block(i, j):
        return align(complement(common, inter[i, j]), residual[i])

    d, x, y = block(0, 1), block(0, 2), block(1, 2)
    if list(map(len, (x, y, d))) != [3] * 3:
        raise ArithmeticError("complements")
    return [
        common + x + [a ^ b for a, b in zip(x, d)],
        common + [a ^ b for a, b in zip(y, d)] + y,
        common + x + y,
    ]


def loops(adj):
    paths = {0: [0]}
    q = deque([0])
    tree = set()
    while q:
        i = q.popleft()
        for j in adj[i]:
            if j not in paths:
                paths[j] = paths[i] + [j]
                tree.add(tuple(sorted((i, j))))
                q.append(j)
    if len(paths) != len(adj):
        raise ArithmeticError("disconnected")
    return [
        paths[i] + paths[j][::-1]
        for i, row in enumerate(adj)
        for j in row
        if i < j and (i, j) not in tree
    ]


def analyse(t):
    rows, systems, adj = load_fibre(t)
    labels = []
    reps = []
    for row in rows:
        key = sorted(binary(row))
        if key not in reps:
            reps.append(key)
        labels.append(reps.index(key))
    ids = range(len(reps))
    cols = [list(map(pack, systems[labels.index(i)].columns)) for i in ids]
    res = [pack(systems[labels.index(i)].rhs) for i in ids]
    spaces = list(map(kernel, cols))
    for j, s in enumerate(systems):
        i = labels[j]
        if any(
            pair(v, c) for v in spaces[i] for c in [*map(pack, s.columns), res[i] ^ pack(s.rhs)]
        ):
            raise ArithmeticError("residue does not descend")
    common = kernel(sum(cols, []))
    inter = {(i, j): kernel(cols[i] + cols[j]) for i in ids for j in ids}
    flat = frames(common, inter, res)
    for i in ids:
        if len(basis(flat[i])) != 16 or len(basis(flat[i] + spaces[i])) != 16:
            raise ArithmeticError("frame")
    edges = []
    maps = {"local": {}, "flat": {}}
    for i in ids:
        for j in ids:
            shared = inter[i, j]
            if any(pair(res[i] ^ res[j], v) for v in shared):
                raise ArithmeticError("pair disagreement")
            anchor = next((v for v in shared if pair(res[i], v)), None)

            def local(a):
                return shared + align(complement(shared, spaces[a]), res[a], anchor)

            for name, (u, v) in (("local", (local(i), local(j))), ("flat", (flat[i], flat[j]))):
                move = mapper(u, v)
                if any(move(x) != x for x in shared) or any(
                    pair(res[i], x) != pair(res[j], move(x)) for x in spaces[i]
                ):
                    raise ArithmeticError("bad edge transport")
                maps[name][i, j] = move
            if i >= j:
                continue
            compatible = []
            count = 0
            for order, g in mappings(reps[i], reps[j]):
                count += 1
                m = action(g)
                target = sorted(basis(cols[j]), reverse=True)
                if any(reduce(apply(m, x), target) for x in cols[i]):
                    raise ArithmeticError("Jacobian")
                if not reduce(apply(m, res[i]) ^ res[j], target):
                    compatible.append(order)
            edges.append(
                dict(
                    pair=(i, j),
                    common=len(shared),
                    witnesses=2 ** (len(shared) - 1) if anchor else 0,
                    product_maps=count,
                    compatible=compatible,
                )
            )
    for transport in maps.values():
        for i in ids:
            for j in ids:
                if any(transport[j, i](transport[i, j](x)) != x for x in spaces[i]):
                    raise ArithmeticError("reverse transport")
    probe = witness([systems[0]])["mask"]
    if witness(systems) is not None:
        raise ArithmeticError("ambient witness")
    paths = []
    for path in loops(adj):
        result = dict(path=path)
        for name, transport in maps.items():

            def follow(p):
                for a, b in zip(path, path[1:]):
                    p = transport[labels[a], labels[b]](p)
                return p

            rank = len(basis(x ^ follow(x) for x in spaces[0]))
            result[name] = dict(rank=rank, probe=follow(probe))
            if name == "flat" and rank:
                raise ArithmeticError("holonomy")
        paths.append(result)
    return dict(
        tensor=t,
        vertices=labels,
        adjacency=adj,
        edges=edges,
        frames=flat,
        common=common,
        readings=[[pair(b, v) for v in f] for b, f in zip(res, flat)],
        probe=probe,
        transported=[maps["flat"][0, i](probe) for i in ids],
        cycles=paths,
    )


def run():
    return {name: analyse(t) for name, t in trials()}

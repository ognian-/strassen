"""When can a witness on a tree survive restoring all the overlaps?"""

import json
from itertools import combinations, product
from random import Random
from time import perf_counter

from ..campaign10 import ARCHIVE
from ..ten.transport import dot, quotient, representatives, t


def data(r):
    recipes = tuple(t.minimum_recipes(t.SHAPE, r["tensor"], 5))
    cols = [
        [
            t.pack(c)
            for c in t.digit(
                t.SHAPE, representatives(t.SHAPE, v), t.bits(t.SHAPE, r["tensor"])
            ).columns
        ]
        for v in recipes
    ]
    spaces = [t.kernel(c) for c in cols]
    if list(map(len, spaces)) != r["dimensions"]:
        raise ArithmeticError("presentation order")
    edges = {}
    for e in r["mixed"]:
        i, j = e["pair"]
        h = t.kernel(cols[i] + cols[j])
        if len(h) != e["dimension"]:
            raise ArithmeticError("overlap")
        edges[i, j] = h
    return cols, spaces, edges


def assignment(options, graph):
    """Exact binary section feasibility with all edge-local restrictions."""
    neighbours = [set() for _ in options]
    for i, j in graph:
        neighbours[i].add(j)
        neighbours[j].add(i)
    common = {(i, j): set(options[i]) & set(options[j]) for i, j in graph}
    section = [None] * len(options)

    def visit(remaining, domains):
        if not remaining:
            return section.copy()
        i = min(remaining, key=lambda j: (len(domains[j]), -len(neighbours[j]), j))
        for x in domains[i]:
            section[i] = x
            future = domains.copy()
            for j in sorted(neighbours[i] & remaining):
                h = common[min(i, j), max(i, j)]
                future[j] = [y for y in domains[j] if y == x or (x not in h and y not in h)]
                if not future[j]:
                    break
            else:
                found = visit(remaining - {i}, future)
                if found:
                    return found

    return visit(set(range(len(options))), options)


def obstruction(opts, edges):
    # Return a minimum-cardinality incompatible collection of edges.
    for k in range(1, len(edges) + 1):
        for chosen in combinations(edges, k):
            if not assignment(opts, chosen):
                return chosen
    return ()


def tree_frames(a, overlaps, tree, section, b):
    # Choose the witness as the first frame vector. Propagate actual
    # bases across each edge, using the identity on the common space.
    frames = [None] * len(a)
    x = section[0]
    frames[0] = [x] + t.align(t.complement([x], a[0]), b, x)
    left = list(tree)
    while left:
        edge = next((e for e in left if sum(frames[i] is None for i in e) == 1), None)
        if edge is None:
            raise ArithmeticError("not a tree")
        left.remove(edge)
        i, j = edge if frames[edge[0]] else edge[::-1]
        h = overlaps[edge]

        def extend(i):
            x = section[i]
            w = h + t.complement(h, [x])
            return w + t.align(t.complement(w, a[i]), b, x)

        f = t.mapper(extend(i), extend(j))
        frames[j] = list(map(f, frames[i]))
        if (
            frames[j][0] != section[j]
            or dot(b, frames[j]) != 1
            or len(t.basis(frames[j])) != len(a[j])
            or any(f(x) != x for x in h)
        ):
            raise ArithmeticError("invalid transport")
    return frames


def equal(a, cols, overlaps, b, points):
    opts = [[x for x in points if t.pair(b, x) and not dot(x, c)] for c in cols]
    edges = list(overlaps)
    failed = obstruction(opts, edges)
    q, ambient = quotient(a, cols, edges)
    if not failed or q != ambient:
        raise ArithmeticError("expected full obstruction")
    # Search all single-edge deletions on triangles. On larger graphs
    # build spanning trees by rotating the order of the edge list.
    trees = set()
    for j in range(len(edges)):
        seen, tree = {0}, []
        order = edges[j:] + edges[:j]
        while len(seen) < len(a):
            e = next(e for e in order if len(set(e) & seen) == 1)
            tree.append(e)
            seen.update(e)
        trees.add(tuple(sorted(tree)))
    if len(a) == 3:
        trees.update(combinations(edges, 2))
    hits = 0
    winner = None
    for tree in sorted(trees):
        section = assignment(opts, tree)
        if section:
            frames = tree_frames(a, overlaps, tree, section, b)
            dim, _ = quotient(a, cols, tree)
            hits += 1
            if winner is None:
                winner = dict(edges=tree, dimension=dim, section=section, frames=frames)
    return dict(
        choices=list(map(len, opts)),
        edges=len(edges),
        quotient=q,
        ambient=ambient,
        minimal=failed,
        trees=len(trees),
        rank_one=hits,
        example=winner,
    )


def unequal(spaces, overlaps, b, seed=1101):
    # One shared map to the smaller dimension. Each right inverse
    # selects a subspace on which all round trips act identically.
    rng = Random(seed)
    n = min(map(len, spaces))
    p = [b]
    for _ in range(20000):
        if len(p) == n:
            break
        v = rng.getrandbits(64)
        if all(len(t.basis(dot(x, a) for x in p + [v])) == len(p) + 1 for a in spaces):
            p.append(v)
    if len(p) != n:
        raise ArithmeticError("projection search")
    frames, lost = [], []
    for a in spaces:
        chosen, image = [], []
        for x in a:
            y = dot(x, p)
            if len(t.basis(image + [y])) > len(image):
                chosen.append(x)
                image.append(y)
        inv = t.mapper(image, chosen)
        frame = [inv(1 << i) for i in range(n)]
        residual = t.basis(x ^ inv(dot(x, p)) for x in a)
        if len(residual) != len(a) - n or any(dot(v, p) for v in residual):
            raise ArithmeticError("lost line")
        frames.append(frame)
        lost.append(residual)
    fixed = []
    for (i, j), h in overlaps.items():
        # Full forward and reverse extensions retract to the selected spaces.
        both = []
        for src, dst in ((i, j), (j, i)):
            inv = t.mapper([1 << k for k in range(n)], frames[dst])
            if any(
                inv(dot(x, p)) != y or t.pair(x ^ y, b) for x, y in zip(frames[src], frames[dst])
            ):
                raise ArithmeticError("round trip")
            both.append(len(h) - len(t.basis(x ^ inv(dot(x, p)) for x in h)))
        fixed.append([i, j, len(h), *both])
    return dict(projection=p, frames=frames, lost=lost, fixed=fixed)


def run(times, inputs):
    results = {}
    points = [t.atom_mask(t.SHAPE, p) for p in product(range(1, 16), repeat=3)]
    for k, r in json.loads((ARCHIVE / "transport.json").read_text()).items():
        start = perf_counter()
        cols, a, overlaps = data(r)
        b = r["reading"]
        results[k] = equal(a, cols, overlaps, b, points) if r["flat"] else unequal(a, overlaps, b)
        times[k] = perf_counter() - start
    return results

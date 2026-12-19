"""Enumerate minimal conflicts of edge-local product sections; optimize retained subspaces."""

import json
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from time import perf_counter

from ..campaign11 import ARCHIVE
from ..eleven.transport import ARCHIVE as TEN, assignment, data, dot, t, tree_frames, unequal


def trees(edges, n):
    for ids in combinations(range(len(edges)), n - 1):
        parent = list(range(n))
        for k in ids:
            i, j = edges[k]
            a, b = parent[i], parent[j]
            if a == b:
                break
            parent = [a if x == b else x for x in parent]
        else:
            yield sum(1 << j for j in ids)


def census(opts, edges):
    def choose(mask):
        return [v for i, v in enumerate(edges) if mask >> i & 1]

    @lru_cache(None)
    def feasible(m):
        return assignment(opts, choose(m))

    # From a minimal unsatisfiable subset every distinct minimal conflict
    # must drop at least one of its edges. A feasible superset prunes a branch.
    cores = {}

    @lru_cache(None)
    def visit(m):
        c = next((x for x in cores if x & m == x), None)
        if c is None:
            if feasible(m):
                return
            c = m
            for i in range(len(edges)):
                if c >> i & 1 and not feasible(c ^ (1 << i)):
                    c ^= 1 << i
            if not c:
                raise ArithmeticError("empty domain")
            degree = Counter(v for e in choose(c) for v in e)
            sub = [feasible(c ^ (1 << i)) for i in range(len(edges)) if c >> i & 1]
            if not all(sub):
                raise ArithmeticError("minimality")
            cores[c] = dict(
                edges=choose(c), deletions=sub, cycle=all(v == 2 for v in degree.values())
            )
        for i in range(len(edges)):
            if c >> i & 1:
                visit(m ^ (1 << i))

    visit((1 << len(edges)) - 1)
    count = good = 0
    for m in trees(edges, len(opts)):
        count += 1
        good += not any(k & m == k for k in cores)
    return dict(
        options=opts,
        edges=edges,
        trees=count,
        good=good,
        cores=list(cores.values()),
        solves=feasible.cache_info().misses,
    )


def triangle(points):
    # Three disjoint diagonal product directions and a shared rank-two
    # covector, supported on a fourth slice.
    def p(i, j, k):
        return t.atom_mask(t.SHAPE, (1 << i, 1 << j, 1 << k))

    u, v = p(3, 0, 3), p(0, 3, 3)
    common = u ^ v
    a = [p(i, i, i) for i in range(3)]
    reading = u ^ a[0] ^ a[1] ^ a[2]
    spaces = [[common, a[i - 1], a[i]] for i in range(3)]
    opts = [
        [x for x in points if t.pair(reading, x) and len(t.basis(w + [x])) == 3] for w in spaces
    ]
    overlap = {(0, 1): [common, a[0]], (1, 2): [common, a[1]], (0, 2): [common, a[2]]}
    r = census(opts, list(overlap))
    if r["trees"] != r["good"] or len(r["cores"]) != 1 or common in points:
        raise ArithmeticError("triangle")
    spans = []
    for j, e in enumerate(overlap):
        edges = [g for g in overlap if g != e]
        spans.append(tree_frames(spaces, overlap, edges, r["cores"][0]["deletions"][j], reading))
    # Identify common with coordinate 1. The three reading-zero differences
    # receive the three nonzero labels of the complementary binary plane.
    frame = []
    for i, w in enumerate(spaces):
        labels = [3, 5, 7]
        inv = t.mapper([1, labels[i - 1], labels[i]], w)
        frame.append([inv(1 << j) for j in range(3)])
    for (i, j), h in overlap.items():
        f = t.mapper(frame[i], frame[j])
        if dot(reading, frame[i]) != 1 or any(f(x) != x for x in h):
            raise ArithmeticError("flat")
    return dict(r, spaces=spaces, reading=reading, terms=[u, v], flat=frame, tree_frames=spans)


def retract(spaces, edges, old):
    p = old["projection"]
    frames = []
    bound = 0
    retained = 0
    losses = []
    for i, a in enumerate(spaces):
        inc = [h for e, h in edges.items() if i in e]
        lost = old["lost"][i]
        if not lost:
            frames.append(old["frames"][i])
            continue

        def choose(require):
            for n in range(len(inc), -1, -1):
                for sub in combinations(inc, n):
                    w = t.basis(sum(sub, []))
                    if len(w) < len(a) and (not require or len(t.basis(w + lost)) > len(w)):
                        return len(inc) - n, w

        lower, _ = choose(False)
        price, w = choose(True)
        bound += lower
        retained += price
        kept = w + t.complement(w + lost, a)
        inv = t.mapper([dot(x, p) for x in kept], kept)
        frames.append([inv(1 << j) for j in range(len(p))])
    for (i, j), h in edges.items():
        for dst in (j, i):
            inv = t.mapper([1 << k for k in range(len(p))], frames[dst])
            losses.append(len(t.basis(x ^ inv(dot(x, p)) for x in h)))
    if sum(losses) != retained or any(dot(x, p) != 1 << i for a in frames for i, x in enumerate(a)):
        raise ArithmeticError("right inverse")
    return dict(
        before=sum(2 * n - x - y for _, _, n, x, y in old["fixed"]),
        bound=bound,
        loss=retained,
        frames=frames,
        losses=losses,
    )


def run(times, inputs):
    xi = json.loads((ARCHIVE / "transport.json").read_text())
    points = [t.atom_mask(t.SHAPE, p) for p in product(range(1, 16), repeat=3)]
    results = dict(triangle=triangle(points))
    for k, r in json.loads((TEN / "transport.json").read_text()).items():
        start = perf_counter()
        cols, spaces, edges = data(r)
        if r["flat"]:
            opts = [[x for x in points if t.pair(r["reading"], x) and not dot(x, c)] for c in cols]
            out = census(opts, list(edges))
            for core in out["cores"]:
                if not core["cycle"]:
                    continue
                vertices = sorted({v for e in core["edges"] for v in e})
                remap = {e: tuple(map(vertices.index, e)) for e in core["edges"]}
                overlaps = {remap[e]: edges[e] for e in core["edges"]}
                trees = []
                for e, section in zip(core["edges"], core["deletions"], strict=True):
                    path = [f for f in overlaps if f != remap[e]]
                    frames = tree_frames(
                        [spaces[v] for v in vertices],
                        overlaps,
                        path,
                        [section[v] for v in vertices],
                        r["reading"],
                    )
                    trees.append(frames)
                core["vertices"] = vertices
                core["frames"] = trees
        else:
            out = retract(spaces, edges, xi[k])
            for seed in range(1201, 1301):
                try:
                    candidate = unequal(spaces, edges, r["reading"], seed)
                except ArithmeticError as exc:
                    if str(exc) != "projection search":
                        raise
                    continue
                q = retract(spaces, edges, candidate)
                if "best" not in out or q["loss"] < out["best"]["loss"]:
                    out["best"] = dict(
                        q, seed=seed, projection=candidate["projection"], lost=candidate["lost"]
                    )
                if q["loss"] == q["bound"]:
                    break
        results[k] = out
        times[k] = perf_counter() - start
    return results

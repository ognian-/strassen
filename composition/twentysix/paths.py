"""Integer repetition envelopes, all tight paths and labelled probes."""

from collections import Counter
from itertools import pairwise
from math import comb
from time import perf_counter

from ..twentyfive import paths as old
from .common import XXIII, XXIV, get


def interval(rules, distances):
    """Positive integer repetitions at which each node is optimal."""
    out = []
    for i, (r, d) in enumerate(zip(rules, distances)):
        start, end = 1, None
        for t, e in zip(rules, distances):
            if r == t and d > e:
                end = 0
                break
            if r < t:
                start = max(start, -((e - d) // (t - r)))
            if r > t:
                stop = (e - d) // (r - t)
                end = stop if end is None else min(end, stop)
        if end is None or start <= end:
            out.append([i, start, end])
    return out


def envelope(records, walks, boundary, side):
    tables = [interval(r["rule"], r["plans"][side]["distance"]) for r in records]
    points = sorted(
        {n for t in tables for i, a, b in t for n in (a, None if b is None else b + 1) if n}
    )
    frames = []
    for a, b in zip(points, points[1:] + [None]):
        samples = []
        for n in sorted({a, (b - 1 if b else a + 1000)}):
            scores = [
                [n * x + y for x, y in zip(r["rule"], r["plans"][side]["distance"])]
                for r in records
            ]
            choices = [old.opt(s) for s in scores]
            actions = [[i for i, l, h in t if l <= n and (h is None or h >= n)] for t in tables]
            if choices != actions:
                raise ArithmeticError("lower envelope")
            reads = old.probes(scores, walks, boundary)
            if samples and samples[0][1] != reads:
                raise ArithmeticError("interval")
            samples.append([[min(t) for t in scores], reads])
        p = samples[0][1]
        free = bool(p["common"])
        decisive = not (p["single"] or free) and sum(p["pairs"].values()) == 320
        fee = min([p["cheapest"][2]] + ([0] if free else []) + [x[2] for x in p["single"]])
        mass = [sum(r["plans"][side]["ways"][i] for i in v) for r, v in zip(records, choices)]
        frames.append(
            dict(
                start=a,
                stop=b - 1 if b else None,
                goals=choices,
                paths=mass,
                reads=p,
                minimum=fee,
                identified=decisive,
                costs=samples[0][0],
            )
        )
    if not frames[-1]["identified"]:
        raise ArithmeticError("limit")
    earliest = next(i for i, v in enumerate(frames) if v["identified"])
    eventual = 1 + max([-1] + [i for i, v in enumerate(frames) if not v["identified"]])
    return dict(
        first=frames[earliest]["start"],
        eventual=frames[eventual]["start"],
        table=tables,
        frames=frames,
    )


def graph():
    trees = old.vii.planar(0, 8)
    ids = {tr: i for i, tr in enumerate(trees)}
    edges = sorted(
        (i, ids[w]) for i, tr in enumerate(trees) for w in old.vii.rotations(tr) if i < ids[w]
    )
    shapes = [set(old.nodes(t)[1]) for t in trees]
    return shapes, edges


def tight(plan, changes):
    distance = plan["distance"]
    root = plan["root"]
    previous = [[] for x in distance]
    for (i, j), charge in changes.items():
        d = distance[i] + sum(charge) - distance[j]
        if d < 0:
            raise ArithmeticError("edge price")
        if not d:
            previous[j].append(i)
    choices = [None] * len(distance)
    for j in sorted(range(len(distance)), key=distance.__getitem__):
        v = sorted([w + (j,) for i in previous[j] for w in choices[i]]) if j != root else [(j,)]
        choices[j] = v
        if not v or len(v) != plan["ways"][j]:
            raise ArithmeticError("path")
    return previous, choices


def transports(plans, geom):
    maps = [[tuple(w) for w in op] for op in geom["maps"]]
    old.verify_maps(maps)
    r, s, t, z = maps
    read, other = [old.reader([tuple(e) for e in cols]) for cols in geom["chords"]]
    mirror = geom["mirror"]
    stats = Counter()
    for previous, choices, changes, bills in plans:
        for j, paths in enumerate(choices):
            stats["pairs"] += comb(len(paths), 2)
            for w in paths:
                if sum(sum(changes[x]) for x in pairwise(w)) != bills[j]:
                    raise ArithmeticError("path price")
                stats["routes"] += 1
                stats["moves"] += len(w) - 1
                loop = w + paths[0][-2::-1]
                v = tuple(mirror[x] for x in loop)
                a, b, c, d = read(loop), read(v), other(loop), other(v)
                if (
                    old.replace(a, r) != b
                    or old.replace(a, s) != c
                    or old.replace(c, t) != d
                    or old.replace(b, s) != d
                    or old.replace(d, z) != b
                ):
                    raise ArithmeticError("word")
                stats["syllables"] += sum(map(len, (a, b, c, d)))
    return stats


def run(times, inputs):
    started = perf_counter()
    before = get("paths")
    geom = get("paths", XXIII)["geometry"]
    prior = {tuple(r["cells"]): r for r in get("paths", XXIV)["grid"]}
    grid = get("grid", XXIV)["rows"]
    walks = list(zip(*(prior[tuple(r["sites"])]["walks"] for r in grid)))
    boundary = list(zip(*(r["values"] for r in grid)))
    import json

    if json.loads(json.dumps(old.run({}, inputs))) != before:
        raise ArithmeticError("control")
    times["replay"] = perf_counter() - started
    started = perf_counter()
    shapes, edges = graph()
    trees = []
    plans = []
    for g, r in zip(grid, before["records"], strict=True):
        counts = {(a, b): k for a, b, k in r["tables"]}
        mark = prior[tuple(g["sites"])]["bits"]
        for p in r["plans"]:
            distance, prefix, ways, changes = old.transport(p["root"], shapes, counts, edges, mark)
            previous, paths = tight(p, changes)
            if distance != p["distance"] or any(a != b[:2] for a, b in zip(prefix, paths)):
                raise ArithmeticError("shortest")
            trees.append([r["mask"], p["root"], previous])
            plans.append([previous, paths, changes, distance])
    stats = transports(plans, geom)
    times["all"] = perf_counter() - started
    started = perf_counter()
    data = [envelope(before["records"], walks, boundary, side) for side in range(2)]
    masks = [g["mask"] for g in grid]
    perm = [masks.index(sum(1 << (-i % 4) for i in range(4) if (m >> i) & 1)) for m in masks]

    def reflected(probes):
        return [tuple(row[i] for i in perm) for row in probes]

    both = [
        envelope(before["records"], reflected(walks), reflected(boundary), side)
        for side in range(2)
    ]
    for a, b in zip(data, reversed(both)):
        if [
            v["reads"] | {"common": sorted(geom["mirror"][j] for j in v["reads"]["common"])}
            for v in a["frames"]
        ] != [v["reads"] for v in b["frames"]]:
            raise ArithmeticError("reflected probes")

    times["envelope"] = perf_counter() - started
    return dict(stats=stats, predecessors=trees, roots=data, mirrored=both)

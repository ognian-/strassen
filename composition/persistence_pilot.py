"""Finite spatiotemporal Rips probes on Campaign XXX's certified paths."""

import json
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from random import Random

from .campaign6 import report_json

ROOT = Path(__file__).resolve().parents[1] / "artifacts"
OUTPUT = ROOT / "campaign31/persistence_pilot.json"


def replay(cut):
    """Check all odd-list replies by walking ordinary steps from the integers."""
    d, length = cut["cut"]
    paths, held, ordinary = [], [], []
    for x, v in cut["rows"]:
        odds, last, full = {}, [], []
        for t in range(d + length + 1):
            assert x != 1 or t == d + length
            if x % 2:
                odds[x] = t
                y = x
            if t >= d:
                last.append(y)
                full.append(x)
            x = 3 * x + 1 if x % 2 else x // 2
        assert odds[v] == d and odds[1] == d + length <= cut["clock"]
        paths.append(odds)
        held.append(last)
        ordinary.append(full)
    suffixes = [{v for v, t in path.items() if t >= d} for path in paths]
    joins = [
        [min(path[v] for v in suffix.intersection(path)) - d for suffix in suffixes]
        for path in paths
    ]
    frames = list(zip(*held, strict=True))
    ranks = []
    premature = []
    for e, (frame, raw) in enumerate(
        zip(frames, zip(*ordinary, strict=True), strict=True)
    ):
        for y, row in zip(frame, joins, strict=True):
            assert all((t <= e) == (y == z) for t, z in zip(row, frame, strict=True))
        ranks.append(len(set(frame)))
        if len(set(raw)) != ranks[-1]:
            premature.append([e, len(set(raw))])
    for e, rank, mass, peak in cut["lag"]:
        counts = Counter(frames[e])
        assert [
            len(counts),
            sum(c * c for c in counts.values()),
            max(counts.values()),
        ] == [rank, mass, peak]
    return frames, {
        "k": cut["k"],
        "t": cut["t"],
        "beta0": ranks,
        "ordinary_mismatches": premature,
    }


def blocks(frames):
    """Exchangeable arithmetic labels with identical times and multiplicity."""
    live = defaultdict(list)
    for t, frame in enumerate(frames):
        for x, count in Counter(frame).items():
            live[x].append((t, count))
    classes = defaultdict(list)
    for x, times in live.items():
        classes[tuple(times)].append(x)
    return list(classes.values())


def shuffled(frames, classes, seed):
    rng = Random(seed)
    perm = {}
    for group in classes:
        values = group.copy()
        rng.shuffle(values)
        perm.update(zip(group, values, strict=True))
    return [tuple(perm[x] for x in frame) for frame in frames]


def contact(frames, start, end, modulus):
    """A pair is an edge if close at ANY sampled time in the closed interval."""
    assert 0 <= start <= end < len(frames)
    edges = set()
    for frame in frames[start : end + 1]:
        groups = defaultdict(list)
        for i, x in enumerate(frame):
            groups[x % modulus if modulus else x].append(i)
        for group in groups.values():
            edges.update(combinations(group, 2))
    return edges


def reduce_column(basis, column):
    while column:
        pivot = column.bit_length()
        if pivot not in basis:
            basis[pivot] = column
            return
        column ^= basis[pivot]


def homology(n, source, target):
    """Unreduced Betti numbers and inclusion rank on H1 over F_2."""
    assert source <= target
    # In one edge coordinate system, add the source before the remaining edges.
    # A spanning forest supplies a basis of cycles, extended at the target.
    children = [set() for _ in range(n)]
    parent = list(range(n))
    path = [0] * n
    cycles = []
    triangles = {}
    edge = {}

    def root(i):
        walk = 0
        while i != parent[i]:
            walk ^= path[i]
            i = parent[i]
        return i, walk

    def extend(edges):
        for i, j in sorted(edges):
            bit = 1 << len(edge)
            edge[i, j] = bit
            a, p = root(i)
            b, q = root(j)
            if a == b:
                cycles.append(p ^ q ^ bit)
            else:
                parent[a] = b
                path[a] = p ^ q ^ bit
            for k in children[i] & children[j]:
                reduce_column(
                    triangles,
                    bit ^ edge[min(i, k), max(i, k)] ^ edge[min(j, k), max(j, k)],
                )
            children[i].add(j)
            children[j].add(i)
        return [n - len(edge) + len(cycles), len(cycles) - len(triangles)]

    before = extend(source)
    split = len(cycles)
    after = extend(target - source)
    boundaries = len(triangles)
    for z in cycles[:split]:
        reduce_column(triangles, z)
    return [before, after, len(triangles) - boundaries]


def simultaneous(frames, end, modulus, later):
    """What does filling every window clique lose relative to actual meetings?"""
    n = len(frames[0])
    graph = contact(frames, 0, end, modulus)
    target = contact(frames, 0, later, modulus)
    coordinates = {edge: 1 << i for i, edge in enumerate(sorted(target))}
    boundaries = {}
    times = defaultdict(list)
    for t, frame in enumerate(frames[: later + 1]):
        groups = defaultdict(list)
        for i, x in enumerate(frame):
            groups[x % modulus].append(i)
        for group in groups.values():
            if t <= end:
                for pair in combinations(group, 2):
                    times[pair].append(t)
            # Cone on one vertex generates all the boundaries in this simplex.
            for j, k in combinations(group[1:], 2):
                reduce_column(
                    boundaries,
                    coordinates[group[0], j]
                    ^ coordinates[group[0], k]
                    ^ coordinates[j, k],
                )
        if t == end:
            early = boundaries.copy()
    joint, future = len(early), len(boundaries)
    witness = None
    for i, j in sorted(graph):
        for k in range(j + 1, n):
            if (i, k) in graph and (j, k) in graph:
                old = len(early)
                cycle = coordinates[i, j] ^ coordinates[i, k] ^ coordinates[j, k]
                reduce_column(early, cycle)
                reduce_column(boundaries, cycle)
                if witness is None and old < len(early):
                    support = [times[pair] for pair in combinations((i, j, k), 2)]
                    assert not set.intersection(*map(set, support))
                    witness = {"rows": [i, j, k], "pair_times": support}
    return {
        "joint_rank": joint,
        "flag_rank": len(early),
        "lost": len(early) - joint,
        "still_lost": len(boundaries) - future,
        "first": witness,
    }


def matched(frames):
    """Two genuine subfamilies with isometric windows and different inclusion ranks."""
    examples = []
    pairs = list(combinations(range(5), 2))
    for indices in ([0, 39, 35, 58, 11], [35, 50, 52, 78, 79]):
        trace = [[row[i] for i in indices] for row in frames]
        first_merge = next(t for t, row in enumerate(trace) if len(set(row)) < 5)
        assert first_merge > 17

        def agreement(x):
            assert x
            k = 0
            while not x % 3:
                x //= 3
                k += 1
            return k

        depths = [
            [
                max(agreement(row[i] - row[j]) for row in trace[: end + 1])
                for i, j in pairs
            ]
            for end in (8, 17)
        ]
        graphs = [contact(trace, 0, end, 81) for end in (8, 17)]
        examples.append(
            {
                "indices": indices,
                "suffix_starts": trace[0],
                "first_merge": first_merge,
                "trit_depths": depths,
                "ranks": homology(5, *graphs),
            }
        )
    permutations = [[2, 1, 0, 3, 4], [0, 3, 2, 4, 1]]
    for t, perm in enumerate(permutations):
        x, y = (dict(zip(pairs, ex["trit_depths"][t], strict=True)) for ex in examples)
        assert sorted(perm) == list(range(5))
        assert all(x[i, j] == y[tuple(sorted((perm[i], perm[j])))] for i, j in pairs)
    return {"examples": examples, "permutations": permutations}


def probe(frames, p, modulus):
    n = len(frames[0])
    early = contact(frames, 0, 8, modulus)
    longer = contact(frames, 0, 17, modulus)
    late = contact(frames, 8, 17, modulus)
    half = contact(frames, 0, 34, modulus)
    coarse = contact(frames, 0, 8, modulus // p)
    source, target, forward = homology(n, early, longer)
    _, scaled, scale = homology(n, early, coarse)
    _, final, extended = homology(n, longer, half)
    other, _, backward = homology(n, late, longer)
    return {
        "early": source,
        "longer": target,
        "late": other,
        "half": final,
        "coarse": scaled,
        "forward": forward,
        "backward": backward,
        "extended": extended,
        "scale": scale,
        "edges": list(map(len, (early, longer, late, half, coarse))),
    }


def angle_bars(number):
    data = json.loads((ROOT / f"campaign{number}/angles.json").read_text())
    deaths = Counter()
    for (pos, mask, smallest, gap), count in data["tally"]:
        if smallest == 3:
            assert mask == 7 and gap > 0
            deaths[pos, gap] += count
    if "clauses" in data:
        assert Counter(pos for _, pos, _, _ in data["clauses"]) == Counter(
            {i: sum(c for (j, _), c in deaths.items() if i == j) for i in range(3)}
        )
    return [[pos, gap, count] for (pos, gap), count in sorted(deaths.items())]


def run():
    cuts = json.loads((ROOT / "campaign30/attachments.json").read_text())["cuts"]
    curves = []
    replies = 0
    for cut in cuts:
        trace, curve = replay(cut)
        curves.append(curve)
        replies += len(trace) * len(trace[0]) ** 2
        if (cut["k"], cut["t"]) == (11, 17):
            frames = trace
    classes = blocks(frames)
    scales = [(2, 128), (2, 256), (3, 81), (3, 243)]
    observations = {
        str(m): dict(**probe(frames, p, m), joint=simultaneous(frames, 8, m, 17))
        for p, m in scales
    }
    controls = []
    for seed in range(19):
        shuffled_frames = shuffled(frames, classes, seed)
        assert all(
            Counter(f) == Counter(g)
            for f, g in zip(frames, shuffled_frames, strict=True)
        )
        # Keep the whole zero-scale genealogy and every individual frame.
        controls.append([probe(shuffled_frames, p, m) for p, m in scales])
    return {
        "curves": curves,
        "replies": replies,
        "cut": [11, 17],
        "matched": matched(frames),
        "observations": observations,
        "exchangeable": sum(len(c) for c in classes if len(c) > 1),
        "moduli": [m for p, m in scales],
        "controls": controls,
        "angles": {str(k): angle_bars(k) for k in (29, 30)},
    }


if __name__ == "__main__":
    report = run()
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(report_json(report) + "\n")

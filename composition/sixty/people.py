"""Two individuals realize the whole space of hidden loop readings."""

import argparse
import json
import random
from collections import Counter
from itertools import chain, combinations
from pathlib import Path

from .glue import population, rank

ARCHIVE = Path(__file__).resolve().parents[2] / "artifacts/campaign60"


def collapse(adj, dead, core):
    # Each removed vertex can be mapped to an adjacent one without changing homotopy.
    alive = set(range(len(adj))) - dead
    order = []
    while alive - core:
        before = len(alive)
        for i in sorted(alive - core, reverse=True):
            for j in sorted(adj[i] & alive):
                if (adj[i] & alive) - {j} <= adj[j]:
                    order.append((i, j))
                    alive.remove(i)
                    break
        if len(alive) == before:
            return sorted(alive), order
    return sorted(core), order


def forests(edges, v):
    groups = [
        [1 << i | 1 << j for i, j in edges if ((v >> i ^ v >> j) & 1) == b]
        for b in range(2)
    ]
    return sum(map(rank, groups)) == len(edges)


def find(vertices, edges):
    rng = random.Random(599)
    for k in range(1, 5001):
        m = rng.getrandbits(len(vertices))
        code = sum(((m >> i) & 1) << x for i, x in enumerate(vertices))
        if forests(edges, code):
            return code, k
    raise ValueError(vertices)


def install_chart(a, e, f, interior, holes):
    dead = set(holes)
    core = set.union(*(a[v] for v in holes if v in interior)) - dead
    live, steps = collapse(a, dead, core)
    keep = set(live)
    edges = [(i, j) for i in live for j in sorted(a[i] & keep) if i < j]
    target = (
        len(edges)
        + 1
        - len(live)
        - sum(1 for i, j in edges for k in a[j] & keep if k > j and k in a[i])
    )
    code, attempts = find(live, edges)
    assert forests(edges, code)
    return live, steps, edges, target, code, attempts


def covers(r):
    a, e, f, _, _, _ = population(r)
    interior = {i for i, row in enumerate(a) if len(row) == 14}
    totals = Counter()
    examples = {}
    hardest = 0
    for holes in chain(combinations(range(len(a)), 1), combinations(range(len(a)), 2)):
        if interior.isdisjoint(holes):
            continue
        live, _steps, edges, target, code, k = install_chart(a, e, f, interior, holes)
        key = (target, len(live), len(edges))
        hardest = max(k, hardest)
        totals[key] += 1
        examples.setdefault(key, [holes, live, [v for v in live if (code >> v) & 1]])
    return {
        "types": [[*q, v, *examples[q]] for q, v in sorted(totals.items())],
        "tested": totals.total(),
        "max_trials": hardest,
    }


def edge_pairs(path):
    return zip(path, path[1:] + path[:1], strict=True)


def linear(path, v):
    # Sign of half the number of changes, on x and on x + v together relative to 0 and v.
    mask = 0
    for i, j in edge_pairs(path):
        if (v >> i ^ v >> j) & 1:
            mask ^= 1 << i | 1 << j
    return mask


def parity(path, x):
    return sum((x >> i ^ x >> j) & 1 for i, j in edge_pairs(path)) // 2 % 2


def representative(col, faces):
    x, y, z = faces
    return ((col >> x ^ col >> z) & 1) + 2 * ((col >> y ^ col >> z) & 1)


def solve(eq, n):
    pivots = {}
    for mask, rhs in eq:
        while mask:
            i = mask.bit_length() - 1
            if i not in pivots:
                pivots[i] = (mask, rhs)
                break
            a, b = pivots[i]
            mask ^= a
            rhs ^= b
        assert mask or not rhs
    columns = [0] * n
    for i, (mask, rhs) in sorted(pivots.items()):
        mask ^= 1 << i
        while mask:
            x = mask & -mask
            rhs ^= columns[x.bit_length() - 1]
            mask ^= x
        columns[i] = rhs
    return columns


def presentation(a, e, f, interior, holes, bank):
    _live, steps, _edges, target, code, _ = install_chart(a, e, f, interior, holes)
    assert target + 1 == len(bank)
    parents = list(range(len(a)))
    for i, j in reversed(steps):
        parents[i] = parents[j]
    v = sum(((code >> j) & 1) << i for i, j in enumerate(parents))
    retained = [triangle for triangle in f if set(holes).isdisjoint(triangle)]
    eq = [(linear(q, v), 0) for q in retained]
    eq.extend((linear(q, v), 1 << j) for j, q in enumerate(bank[:-1]))
    columns = solve(eq, len(a))
    for j in range(target):
        x = sum(((c >> j) & 1) << i for i, c in enumerate(columns))
        for t in retained:
            assert {representative(x, t), representative(x ^ v, t)} == {
                0,
                representative(v, t),
            } or (
                representative(v, t) == 0
                and representative(x, t) == representative(x ^ v, t)
            )
        for i, q in enumerate(bank):
            assert parity(q, x) ^ parity(q, x ^ v) ^ parity(q, v) == int(
                i in {j, target}
            )
    return {
        "deleted": holes,
        "paths": bank,
        "labels": [i for i in range(len(a)) if (v >> i) & 1],
        "columns": columns,
        "sides": [sorted(a[i] - set(holes)) for i in holes],
        "old": len(retained),
    }


def run():
    data = json.loads((ARCHIVE / "glue.json").read_text())
    a, e, f, _, _, _ = population(2)
    interior = {i for i, row in enumerate(a) if len(row) == 14}
    panels = {
        k: presentation(a, e, f, interior, *pair)
        for k, pair in data["charts"][1]["examples"].items()
    }
    assert len(panels) == 5
    return {
        "results": [covers(r) for r in (1, 2)],
        "panels": panels,
        "edges": e,
        "faces": f,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), indent=2, sort_keys=True) + "\n")

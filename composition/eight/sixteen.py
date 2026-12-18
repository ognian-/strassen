"""Two sources and extra local sums on the balanced sixteen-point graph."""

import subprocess
from collections import Counter
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory

from .. import parsimony as p
from ..seven.dense import bound
from ..seven.tours import closes
from ..seven.trees import bare, label, normalize
from .legal import emit

T = label((bare(p.BALANCED), bare(p.BALANCED)))
ORDER = list(range(16))
CODE = sorted(normalize(16, x) for x in p.rows(16, ORDER))


def configurations():
    for s in (1, -1):
        for a, b in ((1, 16), (3, 48)):
            yield 0, (a, b, s)
    for y in (1, 5, 85, 257):
        yield y, None


def describe(y, patch):
    moves = [(m, 0) for m in p.clades(T)[:-1]]
    if patch:
        a, b, sign = patch
        return 17, moves + [(a | b, b if sign < 0 else 0)]
    extra = [(m, m & y) for m, _ in moves if m & y not in (0, m)]
    return 18 + len(extra), moves + extra


@lru_cache(None)
def half(moves):
    graph = [{x ^ m for m, s in moves if x & m in (s, s ^ m)} for x in range(256)]
    return [p.distances(graph, x) for x in range(256)]


def metric(y, moves):
    if any(m & 255 and m >> 8 for m, s in moves):
        raise ValueError("cross-half edge")
    left = half(tuple((m, s) for m, s in moves if m & 255))
    right = half(tuple((m >> 8, s >> 8) for m, s in moves if m >> 8))

    def raw(a, b):
        lo, hi = left[a & 255], right[a >> 8]
        return min(lo[b & 255] + hi[b >> 8], lo[255 - (b & 255)] + hi[255 - (b >> 8)])

    root = [min(raw(0, x), raw(y, x)) for x in range(32768)]

    def joined(a, b):
        return min(raw(a, b), root[a] + root[b])

    return raw, joined if y else raw


def attach(targets, raw, y, moves):
    todo = dict.fromkeys(targets, (99, 0))
    path = []

    def visit(x):
        todo.pop(x, None)
        for t in todo:
            todo[t] = min(todo[t], (raw(x, t), x))

    visit(0)
    if y:
        visit(y)
    while todo:
        t = min(todo, key=todo.get)
        dist, x = todo[t]
        for j in reversed(range(dist)):
            for m, s in moves:
                if x & m in (s, s ^ m):
                    v = normalize(16, x ^ m)
                    if raw(v, t) == j:
                        path.append((x, v, (x, v, m, s)))
                        visit(v)
                        x = v
                        break
            else:
                raise ArithmeticError("path")
    return path


def edge(a, b, y, moves):
    # The DP uses 0 for both initial states. Recover the actual source
    # and signed sum before emitting an arithmetic gate.
    for x in (0, y) if a == 0 else (a,):
        for m, s in moves:
            if x & m in (s, s ^ m) and normalize(16, x ^ m) == b:
                return x, b, (x, b, m, s)
    raise ArithmeticError(("edge", a, b))


def regions(y, moves, zs, setup):
    # Split by the first eight and last eight sorted row masks. Check
    # disjointness and the absence of edges between the two interiors.
    data = [(y, len(moves)), *moves, *[(z, *(z ^ v for v in CODE)) for z in zs]]
    with TemporaryDirectory() as d:
        exe = Path(d) / "regions"
        subprocess.run(
            ["g++", "-O3", "-std=c++17", Path(__file__).with_name("regions.cpp"), "-o", exe],
            check=True,
        )
        text = "".join(" ".join(map(str, row)) + "\n" for row in data)
        out = subprocess.check_output([exe], input=text, text=True)
    records = {}
    for z, line in zip(zs, out.splitlines(), strict=True):
        values = map(int, line.split())
        if next(values) != z:
            raise ArithmeticError("order")
        sizes, costs, path = [], [], []
        for _ in range(2):
            sizes.append(next(values))
            costs.append(next(values))
            for _ in range(costs[-1]):
                path.append(edge(next(values), next(values), y, moves))
        if list(values):
            raise ArithmeticError("traceback")
        circuit = emit(T, ORDER, z, y, None, path, setup)
        records[z] = dict(method="regions", sizes=sizes, costs=costs, circuit=circuit)
    return records


def experiment(y, patch):
    setup, moves = describe(y, patch)
    raw, d = metric(y, moves)
    lower = {}
    proofs = {}
    for z in range(32768):
        ts = [z ^ r for r in CODE]
        if z != min(ts):
            continue
        targets = [x if x != y else 0 for x in ts]
        lower[z] = setup + bound(d, targets)
        if lower[z] <= 53:
            try:
                proofs[z] = closes(d, targets, 53 - setup)
            except ArithmeticError as e:
                if e.args[0][0] != "unresolved centre":
                    raise
                proofs[z] = dict(method="open")
    if len(lower) != 2048:
        raise ArithmeticError("incomplete")
    pending = [z for z, r in proofs.items() if r["method"] == "open"]
    if pending:
        for z, r in regions(y, moves, pending, setup).items():
            if sum(r["costs"]) + setup <= 53:
                raise ArithmeticError("inconclusive")
            proofs[z] = r
    plans = []
    for z in sorted(
        lower, key=lambda z: (proofs.get(z, {}).get("method") != "regions", lower[z], z)
    )[:32]:
        path = attach([z ^ r for r in CODE], raw, y, moves)
        result = emit(T, ORDER, z, y, patch, path, setup)
        if result["core"] < lower[z]:
            raise ArithmeticError("lower bound")
        plans.append(result)
    return dict(
        y=y,
        patch=patch,
        setup=setup,
        lower=Counter(lower.values()),
        proofs=proofs,
        tested=Counter(x["core"] for x in plans),
        best=min(
            plans + [p["circuit"] for p in proofs.values() if p["method"] == "regions"],
            key=lambda x: x["core"],
        ),
    )


def run():
    return [experiment(y, patch) for y, patch in configurations()]

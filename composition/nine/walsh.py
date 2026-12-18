"""One crossing clade sum, and several orientations sharing the same sums."""

import json
from collections import Counter
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..campaign8 import ARCHIVE
from ..eight.sixteen import CODE, ORDER, T, bound, closes, emit, normalize, p
from .matrix import build


def configs():
    for roots in ((0,), (0, 85)):
        for a, b in ((255, 3840), (15, 3840), (15, 768)):
            for sign in (1, -1):
                yield roots, (a, b, sign)
    for roots in ((0, 255), (0, 85, 170), (0, 85, 255), (0, 85, 170, 255), (0, 85, 5)):
        yield roots, None


def describe(roots, patch):
    moves = {}
    for y in roots:
        for m in p.clades(T)[:-1]:
            s = m & y
            moves.setdefault((m, min(s, s ^ m)), (m, s))
    cost = len(moves) - 16 + 2 * len(roots)
    result = list(moves.values())
    if patch:
        a, b, sign = patch
        result.append((a | b, b if sign < 0 else 0))
        cost += 1
    return cost, result


def invoke(exe, roots, moves, blocks=(), queries=()):
    rows = [(len(roots), len(moves), len(blocks)), roots, *moves, *blocks, *queries]
    data = "".join(" ".join(map(str, row)) + "\n" for row in rows)
    return check_output([exe], input=data.encode())


def matrix(raw, i):
    return [raw[289 * i + 17 * j : 289 * i + 17 * (j + 1)] for j in range(17)]


def radius(m):
    # Integral radii with r_i+r_j <= distance across the split.
    best = []
    for order in (range(16), reversed(range(16))):
        r = list(m[0][1:])
        for i in order:
            for j in range(8 if i < 8 else 0, 16 if i < 8 else 8):
                r[i] = min(r[i], max(0, m[i + 1][j + 1] - r[j]))
        if sum(r) > sum(best):
            best = r
    return best or [0] * 16


def schedule(roots, patch, moves, setup, z, line, *, tree=T):
    values = map(int, line.split())
    path = []
    for _ in range(next(values)):
        x, v = next(values), next(values)
        m, s = next((m, s) for m, s in moves if x & m in (s, s ^ m) and normalize(16, x ^ m) == v)
        path.append((x, v, (x, v, m, s)))
    if list(values):
        raise ArithmeticError("path")
    return emit(tree, ORDER, z, 0, patch, path, setup, centres=roots)


def experiment(exe, roots, patch):
    setup, moves = describe(roots, patch)
    old = json.loads((ARCHIVE / "sixteen.json").read_text())[6]["proofs"]
    blocks = {z: tuple(z ^ v for v in CODE) for z in range(32768) if all(z ^ v >= z for v in CODE)}
    raw = invoke(exe, roots, moves, list(blocks.values()))
    if len(blocks) != 2048 or len(raw) != 2048 * 289:
        raise ArithmeticError("coverage")
    lower, proofs, regions = {}, {}, {}
    for i, (z, ts) in enumerate(blocks.items()):
        m = matrix(raw, i)
        pts = [0 if x in roots else x for x in ts]
        ids = {x: j for j, x in enumerate(pts, 1)}
        ids[0] = 0
        extra = {}

        def d(x, y):
            if x in ids:
                return m[ids[x]][ids[y]]
            if y not in extra:
                extra[y] = invoke(exe, roots, moves, queries=[(3, *([y] * 16))])
            return extra[y][x]

        lower[z] = setup + bound(d, pts)
        if lower[z] <= 53:
            try:
                proofs[z] = closes(d, pts, 53 - setup)
            except ArithmeticError as e:
                if e.args[0][0] != "unresolved centre":
                    raise
                regions[z] = radius(m)
        if 85 in roots and old.get(str(z), {}).get("method") == "regions":
            regions[z] = radius(m)
    if len(regions) > 32:
        raise ArithmeticError(("too many regional checks", len(regions)))
    chosen = sorted(lower, key=lambda z: (z not in regions, lower[z], z))[:32]
    queries = [(1, *blocks[z]) for z in chosen] + [(2, *blocks[z], *r) for z, r in regions.items()]
    out = invoke(exe, roots, moves, queries=queries).splitlines()
    plans = {}
    for z, line in zip(chosen, out[:32], strict=True):
        plans[z] = schedule(roots, patch, moves, setup, z, line)
        if plans[z]["core"] < lower[z]:
            raise ArithmeticError("tour")
    for (z, r), line in zip(regions.items(), out[32:], strict=True):
        a, b, c, d = map(int, line.split())
        regions[z] = dict(radii=r, sizes=(a, c), costs=(b, d), upper=plans[z]["core"])
        if 85 in roots and old.get(str(z), {}).get("method") == "regions":
            reused = emit(
                T, ORDER, z, 0, patch, old[str(z)]["circuit"]["moves"], setup, centres=roots
            )
            regions[z].update(
                upper=min(plans[z]["core"], reused["core"]),
                inherited=reused["core"],
                dead=reused["dead"],
            )
        if setup + b + d > regions[z]["upper"]:
            raise ArithmeticError("region")
        if lower[z] <= 53 and z not in proofs:
            proofs[z] = dict(method="regions" if setup + b + d > 53 else "open")
    live = [row for row in plans.values() if not row["dead"]]
    return dict(
        live=len(live),
        best_live=min(live, key=lambda r: r["core"], default=None),
        roots=roots,
        patch=patch,
        setup=setup,
        lower=Counter(lower.values()),
        proofs=proofs,
        regions=regions,
        greedy={z: row["core"] for z, row in plans.items()},
        best=min(plans.values(), key=lambda r: r["core"]),
    )


def run(times, inputs):
    result = []
    with TemporaryDirectory() as d:
        exe = build(d, "cross")
        for i, (roots, patch) in enumerate(configs()):
            start = perf_counter()
            result.append(experiment(exe, roots, patch))
            times[i] = perf_counter() - start
    return result

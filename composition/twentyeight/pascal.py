"""Native erasure on arbitrary content, and signed tree-cut controls."""

import json
from collections import Counter
from itertools import combinations, combinations_with_replacement
from math import comb
from pathlib import Path
from subprocess import check_output
from subprocess import run as invoke
from tempfile import TemporaryDirectory
from time import perf_counter

from ..twentyseven import odd
from ..twentyseven import pascal as old
from .common import get

HELD = ((52, 59, 61, 73), (87, 0, 45, 91))
CELLS = old.path_cells()


def coeff(cells):
    pairs = list(combinations_with_replacement(range(4), 2))
    arr = []
    for p in ((), (0,), (1,), (2,), (3,), *pairs):
        mu = old.args([p.count(i) for i in range(4)], old.ORDER)
        raw = old.native_rows(mu)
        rows = [old.base(mu)[i][j] for i, j in cells] + raw[-2:]
        arr.append(rows)
    out = []
    for row in zip(*arr):
        for z in zip(*row):
            out.extend(
                (
                    z[0],
                    *(w - z[0] for w in z[1:5]),
                    *(
                        z[t + 5] - z[i + 1] - z[j + 1] + z[0]
                        for t, (i, j) in enumerate(pairs)
                    ),
                )
            )
    return out


def prepare(cells=CELLS, cap=48, sample=HELD):
    return (
        " ".join(
            map(str, [cap, *coeff(cells), len(sample), *(x for p in sample for x in p)])
        )
        + "\n"
    )


def compile_solver(folder):
    exe = Path(folder) / "minor"
    invoke(
        [
            "g++",
            "-std=c++20",
            "-O3",
            Path(__file__).with_suffix(".cpp"),
            "-lgmpxx",
            "-lgmp",
            "-o",
            exe,
        ],
        check=True,
    )
    return exe


def solve(exe, source):
    return [
        list(map(int, t.split()))
        for t in check_output([exe], text=True, input=source).splitlines()
    ]


def sweep(exe, shift=0, slope=0, cap=48):
    samples = HELD if cap == 48 else tuple(old.points(min(3, cap)))
    lines = solve(exe, prepare(cap=cap, sample=samples) + f"{shift} {slope}\n")
    n = len(samples)
    if cap == 48:
        assert lines[:n] == lines[-n:]
        for v, p in zip(lines, samples):
            i, j, k, l = p
            x = old.args([i + shift + slope * (j + k + l), j, k, l], old.ORDER)
            assert old.minors(x) == v
    (nzero,) = lines[n]
    data = lines[n + nzero + 1 : -n]
    assert len(data) == 10
    sections = []
    for row in data:
        assert len(row) == 125
        sections.append([row[k : k + 5] for k in range(0, 125, 5)])
    stats = []
    for h in range(25):
        sums = [
            [sum(z[h][i] for z in sections[d::2]) for i in range(4)] for d in range(2)
        ]
        assert all(sum(a[:3]) == comb(cap + 4, 4) for a in sums)
        if cap == 48 and shift:
            for a in sums:
                assert not min(a[0], a[2])
            assert sums[0][0] * sums[1][2] == 0 and sums[0][2] * sums[1][0] == 0
        stats.append(sums)
    if cap == 48:
        assert not nzero
    return {
        "shift": shift,
        "slope": slope,
        "held": lines[:n],
        "zero": lines[n + 1 : n + nzero + 1],
        "sections": sections,
        "counts": stats,
    }


def spanning(n, edges):
    adj = [[] for i in range(n)]
    for i, j in edges:
        adj[i].append(j)
        adj[j].append(i)
    p = {0: None}
    path = {0: [0]}
    order = [0]
    for v in order:
        for i in sorted(adj[v]):
            if i not in p:
                p[i] = v
                path[i] = [*path[v], i]
                order.append(i)
    assert len(p) == n
    cycles = Counter()
    for i, j in edges:
        if p[i] == j or p[j] == i:
            continue
        L = len(set(path[i]) ^ set(path[j])) + 1
        cycles[L] += 1
    weights = [(-1) ** (len(path[i]) - 1) for i in range(n)]
    count = [1] * n
    for v in reversed(order[1:]):
        weights[p[v]] += weights[v]
        count[p[v]] += count[v]
    return {
        "parent": [p[i] for i in range(n)],
        "cycles": sorted(cycles.items()),
        "cuts": weights[1:],
        "directed": count[1:],
    }


def middle():
    out = []
    for sample in get("odd"):
        n = sample["n"]
        t = odd.p.loop_rows(n)
        ids = [i for i, v in enumerate(t[0]) if 2 * (n - v) == n - 1]
        assert ids == sample["middle"]
        edges = [
            (i, j)
            for i, j in combinations(range(len(ids)), 2)
            if t[ids[i]][ids[j]] == 1
        ]
        a = spanning(len(ids), edges)
        assert any(k % 2 for k, c in a["cycles"])
        out.append({"n": n, "size": len(ids), "edges": len(edges), "data": a})
    return out


def replacement(exe, profiles):
    norms = old.chiral.old.pascal.SIGNS
    r = old.native_rows((1, 1, 1, 1))
    u, v = [sum(x * y for x, y in zip(norms, t)) for t in r[-2:]]
    debt = [s * (u * b - v * a) for s, a, b in zip(norms, *r[-2:])]
    assert sum(debt) == 0
    candidates = []
    for g, (l, h) in enumerate(old.PAIRS):
        for k in range(16):
            if k % 4 == k // 4 or (g, k) in CELLS:
                continue
            i, j = sorted(
                x
                for x, q in enumerate(old.PATH)
                if 4 * old.ORDERS[q][l] + old.ORDERS[q][h] == k
            )
            assert (j - i) % 2
            for z in range(i, j):
                edges = [
                    (old.PATH[a], old.PATH[a + 1]) for a in range(23) if a != z
                ] + [(old.PATH[i], old.PATH[j])]
                good = True
                for cut in range(23):
                    side = {0}
                    for _ in range(23):
                        for t, (a, b) in enumerate(edges):
                            if t != cut and (a in side or b in side):
                                side.update((a, b))
                    if not sum(debt[q] for q in side):
                        good = False
                        break
                candidates.append([z, g, k, j - i + 1, good])
    candidates.sort()
    lengths = {k for t in profiles for k, n in t["data"]["cycles"] if not k % 2}
    selected = {}
    for z, g, k, L, ok in candidates:
        if L not in lengths or (L, ok) in selected:
            continue
        cells = CELLS[:]
        cells[z] = (g, k)
        results = solve(exe, prepare(cells, -1, list(old.points(7))))
        assert ok == all(results[0])
        selected[L, ok] = [
            z,
            g,
            k,
            sum(all(a) for a in results),
            [i for i, t in enumerate(results[0]) if not t],
        ]
    return {
        "lengths": sorted(lengths),
        "cases": candidates,
        "examples": sorted(selected.items()),
    }


def run(times, inputs):
    begin = perf_counter()
    before = get("pascal")
    assert json.loads(json.dumps(old.run({}, inputs))) == before
    times["controls"] = perf_counter() - begin
    with TemporaryDirectory() as d:
        begin = perf_counter()
        exe = compile_solver(d)
        times["compiler"] = perf_counter() - begin
        begin = perf_counter()
        short = solve(exe, prepare(cap=-1, sample=list(old.points(7))))
        assert len(short) == 330 and all(all(v) for v in short)
        # For each positive minimum and one nonzero gap up to 48.
        first = []
        for j in (1, 2, 3):
            pts = [
                (m, *[v if i == j else 0 for i in (1, 2, 3)])
                for m in range(48)
                for v in range(1, 49 - m)
            ]
            vals = solve(exe, prepare(cap=-1, sample=pts))
            first.append(
                [
                    [
                        sum(x < 0 for x in z),
                        sum(x == 0 for x in z),
                        sum(x > 0 for x in z),
                        sum(z),
                    ]
                    for z in zip(*vals)
                ]
            )
        times["two_levels"] = perf_counter() - begin
        begin = perf_counter()
        base = sweep(exe)
        assert first == [[v[:4] for v in piece] for piece in base["sections"][2:8:2]]
        times["all"] = perf_counter() - begin
        begin = perf_counter()
        cone = sweep(exe, 19, 32)
        times["cone"] = perf_counter() - begin
        begin = perf_counter()
        covered = solve(exe, prepare(cap=-2, sample=[]) + "256 24\n")
        assert len(covered) == 1
        for d in range(1, 4):
            cap = 256 if d == 1 else 24
            assert covered[0][2 * d - 2] == sum(
                comb(3, d) * comb(g - 1, d - 1) * (19 + 32 * g)
                for g in range(d, cap + 1)
            )
        times["finite"] = perf_counter() - begin
        begin = perf_counter()
        odd_graphs = middle()
        examples = replacement(exe, odd_graphs)
        times["cuts"] = perf_counter() - begin
    return {
        "control": before["certificate"]["counts"],
        "two_levels": first,
        "sample": len(short),
        "basic": base,
        "cone": cone,
        "finite": covered,
        "odd": odd_graphs,
        "exchange": examples,
    }

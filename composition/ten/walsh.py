"""Replace a single internal clade in the one- and two-centre setups."""

import json
from collections import Counter
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..nine import walsh as w
from ..seven.tours import one_tree
from .matrix import build


def changes(t):
    if isinstance(t, int):
        return
    for a, b in (t, t[::-1]):
        if not isinstance(a, int):
            for x, y in (a, a[::-1]):
                yield (x, b), y
            for z in changes(a):
                yield z, b


def describe(t, roots):
    terms = {}
    for y in roots:
        for m in w.p.clades(t)[:-1]:
            s = m & y
            terms.setdefault((m, min(s, s ^ m)), (m, s))
    return len(terms) - 16 + 2 * len(roots), list(terms.values())


def configs():
    for roots, setup in (((0,), 16), ((0, 85), 25)):
        for t in changes(w.T):
            n, moves = describe(t, roots)
            if n == setup:
                yield t, roots, n, moves


def terminals(m, roots, ts):
    ids = [0] + [i + 1 for i, v in enumerate(ts) if v not in roots]
    return [[m[i][j] for j in ids] for i in ids]


def screen(exe, setup, roots, blocks, raw):
    lower = {}
    weak = {}
    tables = {}
    for i, (z, ts) in enumerate(blocks.items()):
        m = w.matrix(raw, i)
        table = terminals(m, roots, ts)
        n = len(table)
        price = setup + w.bound(lambda x, y: table[x][y], range(1, n))
        lower[z] = price
        if price <= 55:
            weak[z] = [n, 55 - setup, *sum(table, [])]
            tables[z] = table
    data = "".join(" ".join(map(str, row)) + "\n" for row in weak.values())
    lines = check_output([exe], input=data, text=True).splitlines()
    proofs = {}
    for z, line in zip(weak, lines, strict=True):
        cost, i, j, *g = map(int, line.split())
        mat = [[8 * x for x in r] for r in tables[z]]
        if one_tree(mat, i, j, g)[0] != cost:
            raise ArithmeticError("one-tree")
        lower[z] = max(lower[z], setup + (cost + 15) // 16)
        proofs[z] = (cost, i, j, g)
    return lower, proofs


def experiment(graph, tours, t, roots, setup, moves):
    blocks = {
        z: tuple(z ^ v for v in w.CODE) for z in range(32768) if all(z ^ v >= z for v in w.CODE)
    }
    raw = w.invoke(graph, roots, moves, list(blocks.values()))
    if len(blocks) != 2048 or len(raw) != 2048 * 289:
        raise ArithmeticError("coverage")
    lower, proofs = screen(tours, setup, roots, blocks, raw)
    chosen = sorted(lower, key=lambda z: (lower[z], z))[:24]
    plans = []
    lines = w.invoke(graph, roots, moves, queries=[(1, *blocks[z]) for z in chosen]).splitlines()
    for z, line in zip(chosen, lines, strict=True):
        plan = w.schedule(roots, None, moves, setup, z, line, tree=t)
        if plan["core"] < lower[z]:
            raise ArithmeticError("bounds")
        plans.append(plan)
    live = [p for p in plans if not p["dead"]]
    return dict(
        tree=t,
        roots=roots,
        setup=setup,
        lower=Counter(lower.values()),
        proofs=proofs,
        pending=[z for z in lower if lower[z] <= 55],
        live=len(live),
        best=min(plans, key=lambda x: x["core"]),
        best_live=min(live, key=lambda x: x["core"], default=None),
    )


def run(times, inputs):
    result = []
    with TemporaryDirectory() as d:
        graph = w.build(d, "cross")
        tours = build(d, "tours")
        for i, cfg in enumerate(configs()):
            start = perf_counter()
            result.append(experiment(graph, tours, *cfg))
            times[i] = perf_counter() - start
    return result


def packing(times, inputs, mode):
    old = json.loads((inputs / "walsh.json").read_text())
    first = json.loads((inputs / "cuts.json").read_text()) if mode != "cuts" else [{}] * len(old)
    last = json.loads((inputs / "retry.json").read_text()) if mode == "audit" else [{}] * len(old)
    rounds = {"cuts": 1, "retry": 16, "audit": 0}[mode]
    out = []
    with TemporaryDirectory() as d:
        exe = build(d, "cuts")
        for i, (cfg, r, group, redo) in enumerate(zip(configs(), old, first, last, strict=True)):
            start = perf_counter()
            t, roots, setup, moves = cfg
            if (r["setup"], r["roots"], r["tree"]) != (
                setup,
                list(roots),
                json.loads(json.dumps(t)),
            ):
                raise ArithmeticError("setup")
            zs = r["pending"]
            if mode == "retry":
                zs = [int(z) for z, v in group.items() if v[2] <= 55]
            winners = {**group, **redo}
            if mode == "audit" and set(map(str, zs)) != set(winners):
                raise ArithmeticError("coverage")
            data = {}
            if zs:
                rows = [(roots[-1], len(moves), len(zs), 56 - setup, rounds), *moves]
                for z in zs:
                    row = [z ^ v for v in w.CODE]
                    if mode == "audit":
                        row.append(winners[str(z)][1])
                    rows.append(row)
                records = check_output(
                    [exe], input="".join(" ".join(map(str, row)) + "\n" for row in rows), text=True
                )
                for z, line in zip(zs, records.splitlines(), strict=True):
                    lb, key = map(int, line.split())
                    price = setup + max(lb, (r["proofs"][str(z)][0] + 15) // 16)
                    if mode == "audit" and (lb + setup != 56 or key != winners[str(z)][1]):
                        raise ArithmeticError("certificate")
                    data[z] = (lb, key, price)
            out.append(len(data) if mode == "audit" else data)
            times[i] = perf_counter() - start
    return out


def cuts(times, inputs):
    return packing(times, inputs, "cuts")


def retry(times, inputs):
    return packing(times, inputs, "retry")


def audit(times, inputs):
    return packing(times, inputs, "audit")

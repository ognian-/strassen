"""Stagewise dominance certificates on the rebuilt library and its larger control."""

import json
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from time import perf_counter

from ..campaign13 import ARCHIVE
from ..geometry import indices
from ..thirteen import compiler as x


def library():
    p = json.loads((ARCHIVE / "follow.json").read_text())
    root = x.restore(json.loads((x.ARCHIVE / "compiler.json").read_text())["winners"][1]["host"])
    old = list(dict.fromkeys(h for _, h in x.a.walks(root)))
    hosts = list(dict.fromkeys(h for seed in p["seeds"] for path, h in x.a.walks(old[seed])))
    if len(hosts) != len(p["prices"]):
        raise ArithmeticError("order")
    best = [h for h, c in zip(hosts, p["prices"]) if c == 66]
    return best, {i: best.index(old[i]) for i in p["seeds"]}


def stage_cost(job):
    return len(x.synthesize(job)["gates"])


def certificate(values):
    # Disjoint subcubes of the Boolean request cube, splitting only on
    # bits that change the vector of excess costs. Zero is implicit.
    def visit(m, on, free):
        if not any(values[i] != values[m[0]] for i in m):
            if any(values[m[0]]):
                yield (on, 511 ^ free ^ on, values[m[0]])
            return
        bit = 1 << max(
            indices(free), key=lambda j: sum(values[i] != values[i ^ (1 << j)] for i in m)
        )
        for v in (0, bit):
            yield from visit([i for i in m if i & bit == v], on | v, free ^ bit)

    return list(visit(list(range(512)), 0, 511))


def price(rows, c):
    return c * rows[0] + sum(rows[1:])


def run(times, inputs):
    hosts, ids = library()
    next_step = json.loads((inputs / "search.json").read_text())
    for (i, path), cost in zip(next_step["routes"], next_step["prices"], strict=True):
        if cost == 66:
            h = hosts[i]
            for j in path:
                h = list(x.a.x.flips(h))[j][1]
            if h not in hosts:
                hosts.append(h)

    # The only required reassignment exchanges slots 10 and 22.
    def support(h):
        return [sum(1 << j for j, v in enumerate(w) if v) for a, b, w in h]

    ref = support(hosts[ids[111]])
    supports = []
    for h in hosts:
        target = support(h)
        perm = list(range(23))
        if target[22] == 192:
            perm[10], perm[22] = 22, 10
        if any(v & ~target[j] for v, j in zip(ref, perm)):
            raise ArithmeticError("support")
        supports.append(
            dict(
                swap=perm[10] != 10,
                growth=[[i, target[j]] for i, j in enumerate(perm) if ref[i] != target[j]],
            )
        )
    tasks = {}
    work = []
    t = perf_counter()
    for h in hosts:
        rows = []
        for m in range(1, 512):
            active, plans = x.sliced(h, m)
            stages = [tasks.setdefault((i == 2, v), len(tasks)) for i, (_, v) in enumerate(plans)]
            rows.append([len(active), *stages])
        work.append(rows)
    with ProcessPoolExecutor(4) as pool:
        costs = list(pool.map(stage_cost, tasks, chunksize=8))
    times["solve"] = perf_counter() - t
    ledger = [[[r[0], *(costs[j] for j in r[1:])] for r in rows] for rows in work]
    baseline = ledger[ids[111]]
    before = json.loads((ARCHIVE / "partial.json").read_text())
    for i, k in ids.items():
        for r, v in zip(ledger[k], before["work"][str(i)], strict=True):
            if r != [v[3], *(len(before["stages"][j]["gates"]) for j in v[:3])]:
                raise ArithmeticError("stage replay")
    cert = []
    for i, v in enumerate(ledger):
        delta = [(0, 0, 0, 0)] + [tuple(a - b for a, b in zip(u, w)) for u, w in zip(v, baseline)]
        floors = [min(row) for row in zip(*delta)]
        if any(not (p >= 0 and a >= p and not b and c >= p) for p, a, b, c in delta):
            raise ArithmeticError("dominance")
        pieces = certificate(delta)
        cert.append(
            dict(minima=floors, cubes=pieces, strict=sum(any(d) for d in delta), full=v[-1])
        )
    # Add entry-by-entry multiplication. Enumerate the lower hull for
    # every request, with no arbitrary grid of product prices.
    frontiers = []
    for m, rs in enumerate(zip(*ledger), 1):
        count = m.bit_count()
        modes = [*rs, [3 * count, 0, 0, 2 * count]]
        lines = sorted({(v[0], sum(v[1:])) for v in modes})
        active = []
        for a, b in lines:
            lo = max([Fraction(0)] + [Fraction(b - d, c - a) for c, d in lines if c > a])
            hi = min((Fraction(d - b, a - c) for c, d in lines if c < a), default=None)
            if hi is not None and hi < lo or any(c == a and d < b for c, d in lines):
                continue
            menu = [i for i, v in enumerate(modes) if (v[0], sum(v[1:])) == (a, b)]
            active.append([a, b, str(lo), str(hi) if hi is not None else None, menu])
        if not active:
            raise ArithmeticError("hull")
        frontiers.append(active)
    trials = {}
    for c in (0, 1, 4, 8, 12, 16, 24, 32, 64, 128):
        b = sum(price(r, c) for r in baseline)
        expanded = [min(price(r, c) for r in rs) for rs in zip(*ledger)]
        naive = [(2 + 3 * c) * j.bit_count() for j in range(1, 512)]
        trials[c] = dict(
            host111=b,
            expanded=sum(expanded),
            direct=sum(naive),
            combined=sum(map(min, expanded, naive)),
            wins=sum(a < b for a, b in zip(expanded, naive)),
        )
    return dict(
        ids=ids,
        support=ref,
        embedding=supports,
        stages=len(tasks),
        certificates=cert,
        baseline=baseline,
        frontiers=frontiers,
        prices=trials,
    )


def search(times, inputs):
    hosts, _ = library()
    forest = [
        s["forest_one"]
        for s in json.loads((x.a.x.NINE / "compiler.json").read_text())["smirnov-2"]["stages"]
    ]
    jobs = {}
    paths = {}
    for i, host in enumerate(hosts):
        for path, h in x.a.walks(host):
            paths.setdefault(h, (i, path))
    links = [
        [jobs.setdefault((axis, v), len(jobs)) for axis, v in enumerate(zip(*host))]
        for host in paths
    ]
    with ProcessPoolExecutor(5) as pool:
        stages = list(pool.map(x.stage, ((i, rows, forest[i]) for i, rows in jobs), chunksize=2))
    prices = [x.a.x.f.verify([stages[i] for i in ids]) for ids in links]
    i = min(range(len(prices)), key=lambda j: prices[j])
    h = list(paths)[i]
    programs = [x.a.price((axis, v, forest[axis]))["program"] for axis, v in enumerate(zip(*h))]
    final = x.a.x.f.verify(programs)
    return dict(
        roots=len(hosts),
        stages=len(jobs),
        routes=list(paths.values()),
        prices=prices,
        selected=i,
        programs=programs,
        price=final,
    )

"""Refit signed forests and price every walk of length at most two from two roots."""

import json
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter

from ..campaign11 import ARCHIVE
from ..eight.corrections import orbit_signature
from ..eleven import compiler as x
from ..steering import _canonical

WIRE = (1, 0, 0, -1, -1, 0, 0, 0, 0)


def walks(h):
    yield (), h
    for i, (_, a) in enumerate(x.flips(h)):
        yield (i,), a
        for j, (_, b) in enumerate(x.flips(a)):
            yield (i, j), b


def price(args):
    axis, rows, origin = args
    forms = sorted(set(map(x.f.orient, rows)))
    gain, forest, n, extra = x.f.optimize(forms, 5)
    signed, fixed = x.alphabet(rows, origin)
    _, new = x.alphabet(rows, forest)
    pool = fixed | new | set(extra)
    base = x.solve(rows, axis, fixed)[0]
    refit = x.solve(rows, axis, new)[0]
    best, used = x.solve(rows, axis, pool)
    if best["after"] > min(base["after"], refit["after"]):
        raise ArithmeticError("lost incumbent")
    forbidden = best["after"]
    if axis == 0 and WIRE in used:
        forbidden = None if WIRE in forms else x.solve(rows, axis, pool, WIRE)[0]["after"]
    return dict(
        axis=axis,
        forest=forest,
        gain=gain,
        trials=n,
        fixed=base["after"],
        refit=refit["after"],
        forbidden=forbidden,
        extra=extra,
        outside=sorted(used - signed),
        program=best,
    )


def key(host):
    return tuple(sorted(map(_canonical, host)))


def run(times, inputs):
    xi = json.loads((ARCHIVE / "compiler.json").read_text())["smirnov-2"]
    forest = [
        v["forest_one"]
        for v in json.loads((x.NINE / "compiler.json").read_text())["smirnov-2"]["stages"]
    ]
    h = dict(x.variants())["smirnov-2"]
    first = list(x.flips(h))[xi["best_edit"]["index"]][1]
    hosts = {}
    paths = []
    for root in (h, first):
        routes = []
        for path, host in walks(root):
            routes.append([path, hosts.setdefault(host, len(hosts))])
        paths.append(routes)
    jobs = {}
    links = [
        [jobs.setdefault((axis, rows), len(jobs)) for axis, rows in enumerate(zip(*host))]
        for host in hosts
    ]
    start = perf_counter()
    with ProcessPoolExecutor(6) as pool:
        stages = list(pool.map(price, ((i, rows, forest[i]) for i, rows in jobs)))
    times["solve"] = perf_counter() - start
    results = []
    signatures = {}
    distinct = {}
    for host, ids in zip(hosts, links, strict=True):
        group = [stages[j] for j in ids]
        price_total = x.f.verify([s["program"] for s in group])
        blocked = None if group[0]["forbidden"] is None else sum(s["forbidden"] for s in group)
        results.append(
            dict(
                stages=ids,
                orbit_test=signatures.setdefault(orbit_signature(host), len(signatures)),
                canonical=distinct.setdefault(key(host), len(distinct)),
                fixed=sum(s["fixed"] for s in group),
                refit=sum(s["refit"] for s in group),
                price=price_total,
                forbidden=blocked,
            )
        )
    winners = []
    for routes in paths:
        path, i = min(routes, key=lambda q: (results[q[1]]["price"], len(q[0]), q[0]))
        host = list(hosts)[i]
        ablate = []
        for axis, (idx, rows) in enumerate(zip(results[i]["stages"], zip(*host))):
            s = stages[idx]
            _, fixed = x.alphabet(rows, forest[axis])
            _, new = x.alphabet(rows, s["forest"])
            alphabet = fixed | new | set(s["extra"])
            best, used = x.solve(rows, axis, alphabet)
            changes = []
            for v in sorted(used - set(map(x.f.orient, rows))):
                if sum(map(abs, v)) > 1:
                    alt = x.solve(rows, axis, alphabet, v)[0]
                    changes.append([v, alt["after"] - best["after"]])
            ablate.append(changes)
        winners.append(dict(path=path, index=i, host=host, ablate=ablate))
    return dict(
        first=xi["best_edit"]["index"], walks=paths, results=results, stages=stages, winners=winners
    )

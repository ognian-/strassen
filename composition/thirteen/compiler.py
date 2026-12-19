"""Two more flips from XII, followed by restriction and resynthesis."""

import json
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter
from ..campaign12 import ARCHIVE
from ..twelve import compiler as a, reuse
from ..six.overlap import solve
from ..geometry import indices
from ..cancellation import trace
from ..shared import Circuit


def restore(host):
    return tuple(tuple(tuple(r) for r in t) for t in host)


def run(times, inputs):
    prev = json.loads((ARCHIVE / "compiler.json").read_text())
    forest = [
        v["forest_one"]
        for v in json.loads((a.x.NINE / "compiler.json").read_text())["smirnov-2"]["stages"]
    ]
    root = restore(prev["winners"][1]["host"])
    start = dict(a.x.variants())["smirnov-2"]
    old = {
        a.key(h) for z in (start, list(a.x.flips(start))[prev["first"]][1]) for _, h in a.walks(z)
    }
    hosts = {}
    paths = [(path, hosts.setdefault(h, len(hosts))) for path, h in a.walks(root)]
    jobs = {}
    links = [
        [jobs.setdefault((axis, rows), len(jobs)) for axis, rows in enumerate(zip(*host))]
        for host in hosts
    ]
    now = perf_counter()
    with ProcessPoolExecutor(4) as pool:
        stages = list(pool.map(a.price, ((i, rows, forest[i]) for i, rows in jobs)))
    times["solve"] = perf_counter() - now
    results = []
    keys = {}
    for h, ids in zip(hosts, links, strict=True):
        group = [stages[j] for j in ids]
        price = a.x.f.verify([s["program"] for s in group])
        results.append(
            dict(
                stages=ids,
                canonical=keys.setdefault(a.key(h), len(keys)),
                fresh=a.key(h) not in old,
                fixed=sum(s["fixed"] for s in group),
                refit=sum(s["refit"] for s in group),
                price=price,
            )
        )
    if results[0]["price"] != 67:
        raise ArithmeticError("XII")

    def winner(fresh):
        p, i = min(
            ((p, j) for p, j in paths if not fresh or results[j]["fresh"]),
            key=lambda t: (results[t[1]]["price"], len(t[0]), t[0]),
        )
        return dict(path=p, index=i, host=list(hosts)[i])

    return dict(walks=paths, results=results, stages=stages, best=winner(False), new=winner(True))


def sliced(host, m):
    active = tuple(i for i, (_, _, v) in enumerate(host) if any(v[k] for k in indices(m)))
    stages = []
    for axis in range(3):
        live = tuple(
            k
            for k in range(9)
            if (axis < 2 or m >> k & 1) and any(host[i][axis][k] for i in active)
        )
        rows = tuple(tuple(host[i][axis][k] for k in live) for i in active)
        stages.append((live, rows))
    return active, stages


def synthesize(key):
    adj, rows = key
    r = solve(rows, cap=1000000)
    circuit = Circuit(0, r["gates"], r["outputs"])
    if adj:
        circuit = circuit.transpose(len(rows[0]))
    trace(circuit, tuple(zip(*rows)) if adj else rows)
    return dict(
        gates=circuit.gates, outputs=circuit.outputs, states=r["states"], alphabet=r["alphabet"]
    )


def partial(times, inputs):
    panel = json.loads((inputs / "compiler.json").read_text())
    old = json.loads((ARCHIVE / "reuse.json").read_text())["choices"]
    cones = [reuse.matrix(panel, r) for r in panel["results"]]
    tasks = {}
    work = {}
    root = restore(json.loads((ARCHIVE / "compiler.json").read_text())["winners"][1]["host"])
    hosts = list(dict.fromkeys(h for p, h in a.walks(root)))
    for q, r in enumerate(panel["results"]):
        if q and r["price"] != panel["results"][panel["best"]["index"]]["price"]:
            continue
        host = hosts[q]
        tag = str(q)
        rows = []
        for m in range(1, 512):
            active, plans = sliced(host, m)
            ids = [tasks.setdefault((i == 2, v), len(tasks)) for i, (_, v) in enumerate(plans)]
            rows.append([*ids, len(active), reuse.direct(cones[q], m)])
        work[tag] = rows
    with ProcessPoolExecutor(3) as pool:
        stages = list(pool.map(synthesize, tasks, chunksize=4))
    for rows in work.values():
        for r in rows:
            r.append(r[3] + sum(len(stages[j]["gates"]) for j in r[:3]))
    return dict(
        work=work,
        stages=stages,
        previous=[r[1] for r in old],
        library=[min(reuse.direct(c, m) for c in cones) for m in range(1, 512)],
    )


def stage(job):
    i, v, forest = job
    return a.x.solve(v, i, a.x.alphabet(v, forest)[1])[0]


def follow(times, inputs):
    panel = json.loads((inputs / "compiler.json").read_text())
    forest = [
        v["forest_one"]
        for v in json.loads((a.x.NINE / "compiler.json").read_text())["smirnov-2"]["stages"]
    ]
    root = restore(json.loads((ARCHIVE / "compiler.json").read_text())["winners"][1]["host"])
    old = list(dict.fromkeys(h for _, h in a.walks(root)))
    seeds = [i for i, v in enumerate(panel["results"]) if v["price"] == 66]
    hosts = {}
    paths = []
    for i in seeds:
        for path, h in a.walks(old[i]):
            paths.append([i, path, hosts.setdefault(h, len(hosts))])
    jobs = {}
    links = [
        [jobs.setdefault((axis, v), len(jobs)) for axis, v in enumerate(zip(*host))]
        for host in hosts
    ]
    now = perf_counter()
    with ProcessPoolExecutor(4) as pool:
        stages = list(pool.map(stage, ((i, rows, forest[i]) for i, rows in jobs), chunksize=2))
    times["solve"] = perf_counter() - now
    prices = [a.x.f.verify([stages[i] for i in ids]) for ids in links]
    i, path, j = min(paths, key=lambda r: (prices[r[2]], len(r[1]), r))
    host = list(hosts)[j]
    programs = [a.price((k, v, forest[k])) for k, v in enumerate(zip(*host))]
    price = a.x.f.verify([s["program"] for s in programs])
    return dict(
        seeds=seeds,
        paths=paths,
        prices=prices,
        distinct_stages=len(stages),
        winner=dict(seed=i, path=path, index=j, host=host, programs=programs, price=price),
    )


def selected(inputs):
    """Load program 111 once and return a callable on row-major inputs."""
    panel = json.loads((inputs / "partial.json").read_text())
    root = restore(json.loads((ARCHIVE / "compiler.json").read_text())["winners"][1]["host"])
    for j in (8, 14):
        root = list(a.x.flips(root))[j][1]
    plans = []
    for mask, row in enumerate(panel["work"]["111"], 1):
        active, parts = sliced(root, mask)
        stages = [panel["stages"][j] for j in row[:3]]
        if len(active) != row[3] or len(active) + sum(len(s["gates"]) for s in stages) != row[5]:
            raise ArithmeticError("price")
        plans.append((parts[0][0], parts[1][0], *stages))

    def apply(s, values):
        v = [None, *values]

        def wire(j):
            return v[j] if j > 0 else -v[-j]

        for x, y in s["gates"]:
            v.append(wire(x) + wire(y))
        return tuple(wire(j) for j in s["outputs"])

    def multiply(left, right, mask=511):
        """Return the requested entries in increasing bit order."""
        if len(left) != 9 or len(right) != 9 or not 1 <= mask <= 511:
            raise ValueError("two 3x3 matrices and a nonempty 9-bit mask")
        ix, iy, x, y, z = plans[mask - 1]
        left_values = apply(x, (left[i] for i in ix))
        right_values = apply(y, (right[i] for i in iy))
        return apply(z, (a * b for a, b in zip(left_values, right_values, strict=True)))

    return multiply

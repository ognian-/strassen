"""Price the first genuinely joint signed payment at a 24-action deadline."""

import json
from collections import defaultdict
from pathlib import Path

from .dates import BIG, available
from .loops import inverse, ledger, o

REQUIRES = ("loops", "dates")
DATA = Path(__file__).with_name("_bill538.json")


def charge(j, e, prices):
    # The 631st coordinate is a measurement on slot 30 only.
    bonus = int(j == 30 and abs(e) == 591)
    parity = int(abs(e) == 586) ^ bonus
    cost = 3 - (1 if e > 0 else -1) * (prices.get(abs(e), 0) + 1021 * bonus)
    return parity, cost


def levels(j, values, prices):
    g = defaultdict(dict)
    depth = {0: 0}
    stream = iter(map(int, values.split()))
    for a, b, e, d in zip(stream, stream, stream, stream, strict=True):
        assert depth.setdefault(a, d) == d and depth.setdefault(b, d - 1) == d - 1
        assert e not in g[a] and -e not in g[b]
        g[a][e] = b
        g[b][-e] = a
    # Shortest walks with a prescribed parity and exact length.
    now = {(0, 0): 0}
    reports = []
    for step in range(1, 25):
        later = {}
        for (u, p), x in now.items():
            for e, v in g[u].items():
                if depth[v] > 24 - step:
                    continue
                q, t = charge(j, e, prices)
                key = v, p ^ q
                if key not in later or x + t < later[key]:
                    later[key] = x + t
        now = later
        if not step % 2:
            reports.append([step, now.get((0, 0)), now.get((0, 1))])
    assert min(q for d, q, r in reports if q is not None) >= 0
    assert min((r for d, q, r in reports if r is not None), default=100) >= 18
    return g, reports


def replay(J, rows, *, graphs=None, menu=None, mark=(30, 591)):
    P, pairs, words, _ = J
    paid = words[0]
    by = defaultdict(list)
    for count, j, path in rows:
        assert int(count) == count >= 1
        if graphs is not None:
            v = 0
            assert len(path) <= 24
            for t in path:
                v = graphs[j][v][t]
            assert v == 0
        if menu is not None:
            assert path in menu[j] or inverse(path) in menu[j]
        by[j].extend([path] * count)
    program = []
    checks = {}
    sizes = []
    history = []
    extra = []
    for j, item in enumerate(paid):
        if j in by:
            lengths = []
            for path in by[j]:
                lengths.append(len(path))
                checks[len(program)] = len(program) + len(path)
                program.extend(o.decode(pairs, item[0], r) for r in path)
                extra.extend(path)
            sizes.append([j, lengths])
            balance = ledger(extra)
            history.append([j, len(balance), sum(map(abs, balance.values()))])
        program.append(item)
    assert not ledger(extra) and not o.s.ledger(program)
    full = o.s.history(*P, program, checks)
    assert full["terminal"] == o.s.history(*P, paid)["terminal"]
    x, i = mark
    k = ledger(e for path in by[x] for e in path).get(i, 0)
    return {
        "mark": k,
        "actions": len(extra),
        "loans": full["debt"],
        "blocks": sizes,
        "cuts": history,
    }


def floor(h):
    return 2 * ((1021 * abs(h) + 31 * (h % 2) + 5) // 6)


def tight(j, g, prices):
    # Costs on the reversed arcs can be negative. Store an exact backward
    # dynamic program for each time and final parity. Derive which
    # prefixes can reach the two budgets before materializing their counts.
    edges = {
        a: [(e, b, *charge(j, e, prices)) for e, b in reach.items()]
        for a, reach in g.items()
    }
    distance = [{(0, 0): 0}]
    for _ in range(24):
        row = {(0, 0): 0}
        for (u, p), x in distance[-1].items():
            for e, v, q, t in edges[u]:
                key = v, p ^ q
                if key not in row or row[key] > x + 6 - t:
                    row[key] = x + 6 - t
        distance.append(row)
    assert distance[-1][0, 0] == 0 and distance[-1].get((0, 1), 30) >= 18

    def append(v, e):
        q = dict(v)
        k = abs(e)
        q[k] = q.get(k, 0) + (1 if e > 0 else -1)
        if not q[k]:
            del q[k]
        return tuple(sorted(q.items()))

    costs = {}
    seen = 0
    now = {(0, ()): (0, 0)}
    for t in range(1, 25):
        later = {}
        limits = distance[24 - t]
        for (u, v), (p, x) in now.items():
            for e, b, q, s in edges[u]:
                y = x + s
                d = p ^ q
                if (
                    y + limits.get((b, d), 10**8) > 11
                    and y + limits.get((b, 1 - d), 10**8) > 29
                ):
                    continue
                w = append(v, e)
                later[b, w] = d, y
                if b == 0 and w and y <= 11 + 18 * d:
                    key = w, (dict(w).get(591, 0) if j == 30 else 0)
                    costs[key] = min(costs.get(key, 10**8), y)
        seen += len(later)
        now = later
    return costs, seen


def verify_cuts(costs, data):
    scale, fees, parities = data
    g = dict(fees)
    assert scale == 2 and g[631] == 36
    assert [z for F, z in parities if 631 in F] == [8, 18] and len(parities) == 2
    exact = [0, 0]
    for (v, m), D in costs.items():
        w = dict(v)
        p = (w.get(586, 0) + m) % 2
        w[631] = p
        assert 18 * p <= D <= 11 + 18 * p
        x = sum(g.get(i, 0) * b for i, b in w.items())
        x += sum(z * (sum(w.get(i, 0) for i in F) % 2) for F, z in parities)
        assert scale * D >= x
        exact[p] += scale * D == x
    return exact


def admissible(costs, combo):
    fees, counts = combo
    r = dict(fees)
    active = []
    for (v, m), D in costs.items():
        if D:
            continue
        q = sum(r.get(i, 0) * b for i, b in v)
        assert q <= 0
        if not q:
            active.append((v, m))
    paid = defaultdict(int)
    h = 0
    for (v, m), x in zip(sorted(active), counts, strict=True):
        assert int(x) == x > 0
        h += x * m
        for i, b in v:
            paid[i] += x * b
    assert not any(paid.values()) and h > 0
    return [len(active), h, sum(counts)]


def run(times=None, inputs=None):
    data = json.loads(DATA.read_text())
    x = json.loads((inputs / "loops.json").read_text())
    y = json.loads((inputs / "dates.json").read_text())
    assert 223 in y["cuts"]["all"]["last"] and 591 in y["l24"]
    J = o.jobs()
    menu = available(inputs)
    short = {j: [w for w in menu[j] if len(w) <= 24] for j in BIG}
    controls = [replay(J, rows, menu=menu, mark=(118, 223)) for rows in data["three"]]
    assert [c["mark"] for c in controls] == [1, 1]
    z = dict(data["trees"])
    for j, words in short.items():
        for path in words:
            v = ledger(path)
            dot = sum(z.get(i, 0) * b for i, b in v.items())
            if j == 30:
                dot += 452 * v.get(591, 0)
            assert abs(dot) <= len(path)
    prices = dict(data["prices"])
    graphs = {}
    costs = {}
    stats = []
    for j, values in x["fronts"]:
        g, r = levels(j, values, prices)
        graphs[j] = g
        a, b = tight(j, g, prices)
        for k, d in a.items():
            costs[k] = min(costs.get(k, d), d)
        stats.append([j, len(g), r, len(a), b])
    assert tuple(sorted(graphs)) == BIG
    tree = replay(J, data["tree"], graphs=graphs, menu=short)
    assert tree["mark"] == 1 and tree["actions"] == 452
    eq = verify_cuts(costs, data["cuts"])
    active = admissible(costs, data["combo"])
    batch = []
    for h, rows in data["batch"]:
        c = replay(J, rows, graphs=graphs)
        assert (c["mark"], c["actions"]) == (h, floor(h))
        batch.append(c)
    assert [c["mark"] for c in batch] == list(range(1, 7))
    return {
        "long": controls,
        "tree": tree,
        "fronts": stats,
        "cheap": len(costs),
        "tight": sum(d == 0 for d in costs.values()),
        "sharp_parity": eq,
        "active": active,
        "batch": batch,
    }

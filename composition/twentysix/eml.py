"""Topological lower bounds and streamed EML arrival schedules."""

import json
from time import perf_counter

from ..eml import Graph
from ..twentyfive import eml as prior
from .common import get


def signed_order(columns, e):
    p = prior.old.prior.patch(columns, e)
    g, r, z = p
    records = []
    m = len(e)
    for t, j in enumerate(e):
        rhs = g.ids[("load", str(16 + m + t))]
        lhs = g.ids[("load", str(16 + t))]
        d = g.ids[("-", rhs, lhs)]
        updates = [[], []]
        for i, (op, *args) in enumerate(g.nodes):
            if op != "load" and d in args:
                assert args[-1] == d
                updates[int(op == "-")].append(i)
        assert [len(v) for v in updates] == [sum(x == s for x in columns[j]) for s in (1, -1)]
        records.append((rhs, lhs, d, *updates))
    return p, records


def targets(p, records, order, alias):
    """Permute independent output updates and precompute the signed difference."""
    source, r, z = p
    h, mapping = source.lower()
    one = h.ids["load", 1]
    E = lambda a, b: h.ids["E", a, b]
    X = lambda a: E(a, one)
    L = lambda a: E(one, X(E(one, a)))
    G = lambda a: E(L(X(a)), X(a))
    roots = [mapping[i] for i in r]
    graph = Graph()
    seen = {}

    def insert(i):
        if i not in seen:
            op, *args = h.nodes[i]
            seen[i] = graph.node(op, *args) if op == "load" else graph.node(op, *map(insert, args))
        return seen[i]

    for i, (op, *args) in enumerate(h.nodes):
        if op == "load":
            insert(i)
    if alias:
        for x, y, d, pos, neg in records:
            fresh = mapping[x]
            seen[L(X(fresh))] = seen[fresh]
    cuts = []
    for x, y, d, pos, neg in records:
        a = mapping[d]
        b = mapping[x]
        c = mapping[y]
        # The new-only G(b) fork necessarily precedes the operand merge.
        assert h.support[a] >> G(b) & 1 and h.support[a] >> G(c) & 1
        assert h.nodes[G(b)] == ("E", L(X(b)), X(b))
        if order:
            insert(E(L(G(c)), X(X(c))))
            insert(a)
            if pos:
                insert(X(a))
            for u in pos:
                insert(mapping[u])
            if neg:
                insert(X(E(L(G(a)), X(X(a)))))
            for u in neg:
                insert(mapping[u])
        else:
            for i in range(max(mapping[u] for u in pos + neg) + 1):
                if i not in seen:
                    insert(i)
        cuts.append([seen[v] for v in (one, b, X(b), G(b))])
    end = [insert(i) for i in roots]
    stats = graph.measure(end)
    assert stats["shared"] == z["eml"]["shared"] - 3 * len(records) * int(alias)
    return graph, end, [seen[i] for i in mapping], cuts


def schedule(p, records, order, alias):
    h, end, ids, cuts = targets(p, records, order, alias)
    if order:
        disjoint(h, end, ids, records, alias)
    m = len(records)
    position, curve, first = prior.timeline(h, end, 16, m)
    last = [max(position[ids[j]] for j in (*pos, *neg)) for x, y, d, pos, neg in records]
    assert all(a <= b for a, b in zip(first, last))
    result = prior.billed(curve, list(zip(first, last)))
    price = prior.menu(curve, first, last)
    stats = h.measure(end)
    for a, b, c, g in cuts:
        assert position[c] < position[g]
        if not alias:
            assert curve[position[g]] + 1 >= 38
    return dict(
        gates=stats["shared"],
        loads=stats["loads"],
        peak=result[0],
        trace=result[1],
        spans=list(zip(first, last)),
        cuts=cuts,
    ), price


def disjoint(g, roots, indices, records, alias):
    # The only EML constant in this graph is one. Compute actual channel
    # dependencies, retaining full input labels separate from numeric signs.
    support = []
    for op, *args in g.nodes:
        if op == "load":
            v = 1 << int(args[0]) if isinstance(args[0], str) else 0
        else:
            v = support[args[0]] | support[args[1]]
        support.append(v)
    n = len(records)
    pairs = []
    for i, r in enumerate(roots):
        assert support[r] == (1 << i) | (((1 << (2 * n)) - 1) << 16)
    one = g.ids["load", 1]
    E = lambda a, b: g.ids["E", a, b]
    X = lambda a: E(a, one)
    L = lambda a: E(one, X(E(one, a)))
    for i, (x, y, d, *_) in enumerate(records):
        a, b, v = indices[x], indices[y], indices[d]
        p = a if alias else L(X(a))
        gate = E(p, X(a))
        rhs = E(L(E(L(X(b)), X(b))), X(X(b)))
        assert support[v] == (1 << (16 + i)) | (1 << (16 + n + i))
        assert (g.support[v] >> gate) & 1 and (g.support[v] >> rhs) & 1
        assert support[gate] == 1 << (16 + n + i) and support[rhs] == 1 << (16 + i)
        # A future use of the shared unit is forced after this fork.
        assert (g.support[v] >> E(one, gate)) & 1
        pairs.append([i, a, b, gate, v])
    return pairs


def trial(data, e, reference):
    columns, rows, expected = data
    p, records = signed_order(columns, e)
    a = rows[0]
    b = a.copy()
    for j in e:
        b[j] += len(e) * (-1) ** j
    target = prior.apply(p, expected[0] + [v[j] for v in (a, b) for j in e])
    assert target == reference["target"]
    ref = reference["phases"][1]
    prices = []
    variants = []
    for order, alias in ((False, False), (True, False), (False, True), (True, True)):
        row, cost = schedule(p, records, order, alias)
        rr = dict(
            order=order, alias=alias, gates=row["gates"], peak=row["peak"], peak_at=row["trace"][-1]
        )
        if order:
            assert row["peak"] == 38 - int(alias)
            assert all(
                cost[i][j] == 36 - int(alias) + 2 * (j + 1 - i)
                for i in range(len(e))
                for j in range(i, len(e))
            )
            prices.append(cost)
            if alias:
                rr["spans"] = row["spans"]
        if not alias and not order:
            assert (row["gates"], row["peak"]) == (ref["gates"], ref["stream"])
        variants.append(rr)
    plans = []
    for cap in (37, 38, 43):
        for alias, cost in enumerate(prices):
            path = prior.min_batches(cost, cap)
            if path:
                assert len(path) == (len(e) - 1) // ((cap - 36 + alias) // 2) + 1
            plans.append([cap, alias, path])
    return dict(edit=e, phases=variants, plans=plans)


def run(times, inputs):
    begin = perf_counter()
    before = get("eml")
    assert json.loads(json.dumps(prior.run({}, inputs))) == before
    times["controls"] = perf_counter() - begin
    begin = perf_counter()
    rows = []
    data = prior.old.prior.walsh_data()
    samples = {}
    for v in before["edits"]:
        e = tuple(v["edit"])
        t = trial(data, e, v)
        rows.append(t)
        if e == tuple(range(8)):
            p, records = signed_order(data[0], e)
            for alias in (False, True):
                h, r, ids, keys = targets(p, records, True, alias)
                samples[str(alias)] = dict(g=h.nodes, roots=r, indices=ids, cuts=keys)
    times["edits"] = perf_counter() - begin
    begin = perf_counter()
    from .common import XXIV

    schedule0 = get("eml", XXIV)["chain"]["edits"]
    result = []
    for q in before["policies"]:
        if q["mode"] != "blocked" or q["cost"] != "eml":
            continue
        cap = q["cap"]
        charges = list(q["restart"][:2])
        batches = labels = loads = 0
        path = []
        for step, e in enumerate(schedule0, 1):
            t = next(x for x in rows if list(x["edit"]) == e)
            src = next(x for x in before["edits"] if x["edit"] == e)["phases"][0]
            term = t["phases"][-1]
            cuts = next(c for k, z, c in t["plans"] if k == cap and z)
            assert term["gates"] < q["restart"][1] and src["gates"] < q["restart"][0]
            assert cuts
            batches += len(cuts)
            labels += len(e)
            loads += src["loads"]
            path.append(cuts)
            charges[0] += src["gates"]
            charges[1] += term["gates"]
        result.append(
            dict(
                cap=cap,
                restart=q["restart"],
                gates=charges,
                batches=batches,
                labels=labels,
                patch_source_loads=loads,
                cuts=path,
            )
        )
    times["pricing"] = perf_counter() - begin
    return dict(edits=rows, samples=samples, policies=result)

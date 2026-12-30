"""Essential retained-marker conflicts for one, two or three senders."""

from ..fortyseven.common import past


def cycle(wires, senders):
    keys = [(s, i) for i in range(len(wires)) for s in range(senders)]
    end = keys[-1]
    tasks = []
    for j, key in enumerate(keys):
        if j:
            tasks.append({keys[j - 1]: 0, key: 0})
        r = {key: 1}
        if j == 0:
            r[end] = 0
        tasks.append(r)
    rows = []
    for req in tasks:
        if senders == 1:
            raw = [wires[i][v] for (_, i), v in req.items()]
            rows.append([0] * (2 - len(raw)) + raw)
        else:
            assert len({k for (k, i) in req}) == len(req)
            row = [0] * senders
            for (s, i), v in req.items():
                row[s] = wires[i][v]
            rows.append(row)
    assert len(set(map(tuple, rows))) == len(tasks)
    ids = {a: (i, j) for i, w in enumerate(wires) for j, a in enumerate(w)}
    assert len(ids) == 2 * len(wires)
    demands = []
    for row in rows:
        obligations = {}
        for i, x in enumerate(row):
            if x:
                k, b = ids[x]
                obligations[i % senders, k] = b
        demands.append(obligations)
    assert demands == tasks
    occurrences = {}
    for i, req in enumerate(demands):
        for x, t in req.items():
            occurrences.setdefault(x, [0, 0])[t] |= 1 << i
    assert len(occurrences) == len(wires) * senders
    n = len(rows)
    assert n == 2 * len(wires) * senders - 1
    for i, req in enumerate(demands):
        blocked = 0
        for key, b in req.items():
            blocked |= occurrences[key][1 - b]
        assert blocked == ((1 << ((i - 1) % n)) | (1 << ((i + 1) % n)))
    return {"senders": senders, "size": len(rows), "requests": rows}


def run(times, inputs):
    w = past(56, "turnbooks")["disjoint"]
    assert len(w) == 123
    return {
        "columns": w,
        "obstructions": [cycle(w, r) for r in (1, 2, 3)],
        "controls": costs(),
        "late": [policies(False), policies(True)],
    }


def policies(future):
    """First choice now, then a prescribed action, then optionally a free one."""
    from collections import Counter
    from itertools import combinations, permutations, product

    data = past(54, "maskreplay")
    axes = data["axes"]
    deny = {x: b for x, _, _, b in data["packets"]}
    C = Counter({tuple(s): v for s, v in data["coefficients"]})
    hist = Counter()
    examples = {}
    for ids in permutations(range(len(axes)), 2 + int(future)):
        X, Y = map(axes.__getitem__, ids[:2])
        Z = axes[ids[-1]] if future else [None]
        tables = {}
        for x, y, z in product(X, Y, Z):
            q = tuple(sorted((x, y, z) if future else (x, y)))
            if any(deny[a] >> b & 1 for a, b in combinations(q, 2)):
                continue
            t = sum(C[a,] for a in q) + sum(C[e] for e in combinations(q, 2))
            if future:
                t += C[q]
            row = tables.setdefault(y, {})
            row[x] = min(t, row.get(x, t))
        if not tables:
            continue
        targets = [
            {x for x, c in row.items() if c == min(row.values())}
            for row in tables.values()
        ]
        required = sorted(set.union(*targets))
        one = next(
            A
            for k in range(1, len(X) + 1)
            for A in combinations(X, k)
            if all(any(y in T for y in A) for T in targets)
        )
        key = len(one), len(required)
        hist[key] += 1
        if key not in examples:
            examples[key] = [
                ids,
                one,
                required,
                {i: sorted(T) for i, T in zip(tables, targets, strict=True)},
            ]
    return [[*k, hist[k], examples[k]] for k in sorted(hist)]


def costs():
    from collections import defaultdict
    from fractions import Fraction as Q
    from math import prod

    from ..fiftysix.repeatflag import tariff

    P = past(55, "privatelatch")["transient"]
    readings = {}
    for mode, calls in P.items():
        budgets = {}
        for price in ["reuse", "checks"]:
            chosen = {}
            for name in calls[0]["private"]:
                bills = [trial["private"][name] for trial in calls]
                chosen[name] = (
                    sum(Q(b["pulse"]) for b in bills),
                    sum(b[price] for b in bills),
                )
            chosen["no_latch"] = (
                sum(
                    min(Q(row["prefix"]) for row in trial["plain"].values())
                    for trial in calls
                ),
                0,
            )
            budgets[price] = tariff(chosen)
        readings[mode] = budgets

    D = past(57, "movement_calendar")["directory"]
    assert D["page_bits"] == 1368 and D["page_bill"] == 235607
    fees = []
    for B in (1424, 1488):
        t = {p: n for b, v, p, n, *_ in D["rows"] if v and B == b}
        fees.append(
            {
                "bits": B,
                "common_fee_0_6": 2 * t[3],
                "separate_fee_0_6": t[0] + t[6],
                "paid_each": [
                    [p, t[p], str(Q(235299 - t[p], 17986))] for p in range(10)
                ],
            }
        )

    bundles = defaultdict(dict)
    for i, items in enumerate(past(56, "endletters")):
        for j, r in enumerate(items):
            if "access" in r:
                a, b = r["lengths"][:2]
                bundles[a, b][i] = [j, r["access"]]
    groups = []
    for k, W in sorted(bundles.items()):
        if len(W) < 2:
            continue
        A = [d for _, d in W.values()]
        groups.append(
            [
                k,
                [[i, j] for i, (j, _) in W.items()],
                sum(a[1] for a in A),
                (prod(a[0] for a in A) - 1).bit_length(),
                [sum(a[t] for a in A) for t in (3, 4, 5, 7, 8)],
            ]
        )
    return {"latch": readings, "pages": fees, "lengths": groups}

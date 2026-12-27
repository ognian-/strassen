"""Audit LV worker sidecars and derive all observational timing comparisons."""

import argparse
import json
from itertools import product
from pathlib import Path

from ..fiftyfour._repeat_physical import clocks, host, same
from ..fortyseven.common import past
from .quotes import COST, LENGTHS, MENUS, RULES, expected, legacy, schedule, values


def occupancy(begin, end, threads):
    b = end[1] - begin[1]
    free = end[2] - begin[2]
    assert b + free > 0
    return b * threads / (b + free)


def display(t, z):
    same(z["lengths"], expected(), "LIII encoded sizes")
    same(
        z["schedule"],
        json.loads(json.dumps(list(schedule(lambda j: MENUS[j])))),
        "published schedule",
    )
    same(z["past"], legacy(), "LIV fee crossing")
    same(z["rules"], list(RULES), "rule order")
    assert (
        len(t["workers"]) == len(t["read"]) == 12
        and len(t["build"]) == 13
        and t["threads"] > 0
    )
    clocks(t["read"], 12)
    out = {"runs": []}
    previous = 0
    for j, (start, end, wall, data) in enumerate(t["build"]):
        host(start, end, wall)
        clocks(data, 3)
        assert wall >= data[0] >= data[1] and start[0] >= previous
        previous = end[0]
    costs = [[] for _ in RULES]
    alljobs = []
    for i, ((_, n, menu, policies), jobs) in enumerate(
        zip(z["schedule"], t["workers"], strict=True)
    ):
        ledger = []
        for j, (start, end, wall, data) in enumerate(jobs):
            host(start, end, wall)
            prep, load, comparison, bill, worker = data
            clocks([prep, load, comparison, worker], 4)
            assert len(bill) == n and start[0] >= t["build"][i + 1][1][0]
            assert i == 11 or end[0] <= t["build"][i + 2][0][0]
            for row, goal in zip(bill, z["lengths"][:n], strict=True):
                clocks(row, 5)
                assert row[-1] == goal
            py, c, pc, cc, _ = map(sum, zip(*bill, strict=True))
            assert wall >= worker >= py + c + prep + load + comparison
            build = t["build"][i + 1][2] if j else 0
            busy = occupancy(start, end, t["threads"])
            ledger.append([py, c, load, build, py - c - load - build, busy, pc, cc])
        assert len(ledger) == 2
        span = max(z[1][0] for z in jobs) - min(z[0][0] for z in jobs)
        overlap = max(0, min(z[1][0] for z in jobs) - max(z[0][0] for z in jobs))
        assert not overlap or i % 2
        alljobs.append([n, ledger])
        V = values(n, menu)
        available = [0, 2] if menu[0] is None else [0, 1, 2]
        # Gains relative to each worker's paired Python service.
        paired = [0, *[a - b - ld for a, b, ld, *_ in ledger]]
        # Common direct service, using equal weights on the two fresh
        # Python bills. Include each compiler's independent loader.
        py = (ledger[0][0] + ledger[1][0]) / 2
        common = [0, *[py - b - ld for a, b, ld, *_ in ledger]]
        for k, record in enumerate(policies):
            ask, _, _, a, cap, _, loss = record
            assert a in available
            bills = []
            for base in (paired, common):
                realized = [
                    base[x] - (0 if not x else (menu[x - 1] or 0)) * 10**6
                    for x in range(3)
                ]
                gap = max(realized[x] for x in available) - realized[a]
                err = [realized[x] - V[x] * 10**6 for x in available]
                taxed = gap + ask * COST * 10**6
                assert taxed <= 10**6 * cap + max(err) - min(err)
                bills.extend([taxed, gap + ask * t["read"][i]])
            costs[k].append([ask, loss, cap, *bills])
        out["runs"].append([n, overlap, span, ledger])
    assert len(alljobs) == 12
    out["lengths"] = []
    for n in LENGTHS:
        C = []
        for j in (0, 1):
            trials = [r[j] for m, r in alljobs if n == m]
            C.append(
                [
                    *[sum(v) for v in zip(*trials, strict=True)],
                    sum(v[4] > 0 for v in trials),
                ]
            )
        out["lengths"].append([n, C])
    out["policies"] = [list(map(sum, zip(*g, strict=True))) for g in costs]
    out["price"] = [sum(t["read"]), t["build"][0][2], sum(s[2] for s in t["build"][1:])]
    out["busy"] = occupancy(
        t["build"][0][0], max(t["workers"][-1], key=lambda t: t[1][0])[1], t["threads"]
    )
    return out


def priced(B, T, r, bfs, jet):
    n, first, use, low, high, tapes = B
    sample, setup, skip, jobs = T
    assert use == int(first <= 128) and 0 <= first <= 512
    assert [low, high] == [
        min(8 * n, (c - 5 * n - 2058) // 8) for c in (262144, 1048576)
    ]
    clocks([sample, *setup], 5)
    assert len(jobs) == len(tapes) == 5 and len(skip) == 22 and min(skip) >= 0
    for j, (ticks, log) in enumerate(zip(jobs, tapes, strict=True)):
        clocks(ticks, r - 22)
        assert len(log) == r - 22
        resident = 0
        for i, row in enumerate(log):
            c, f, u, z, h, o, w = row
            assert min(row) >= 0 and w <= o <= 2 * (c + h - f) and f + z <= c
            assert h == resident and row[-2:] == tapes[0][i][-2:]
            if j < 3:
                assert not any((u, z, h))
            else:
                resident += z
                capacity = low if j == 3 else high
                assert resident <= capacity and u <= c and c + h == tapes[2][i][0]
            assert c - f + h == tapes[0][i][0] - tapes[0][i][1]
    # Charge all methods for the per-round empty check. The analytic
    # lower bound needs no signed BFS. The exact calendar pays its BFS.
    base = sum(skip)
    direct, exact, plain, L, H = [base + sum(x) for x in jobs]
    exact += bfs + setup[0]
    plain += jet + setup[1]
    L += jet + setup[1] + setup[2]
    H += jet + setup[1] + setup[3]
    fees = [
        direct,
        exact,
        plain,
        L,
        H,
        *[sample + (v if use else direct + jet) for v in (L, H)],
    ]
    return fees


def exchange(t, z):
    clocks(t["binary"], 2)
    assert len(t["runs"]) == 2 and len(z) == 28
    out = []
    for start, end, wall, graphs in t["runs"]:
        host(start, end, wall)
        assert len(graphs) == 28
        costs = []
        for (case, r, blocks), (bfs, jet, *pairs) in zip(z, graphs, strict=True):
            clocks([bfs, jet], 2)
            for B, T in zip(blocks, pairs, strict=True):
                fees = priced(B, T, r, bfs, jet)
                costs.append([case, r, B[0], B[2], fees])
        groups = []
        for rounds, size in product((23, 27), (3750, 15000)):
            subset = [(a, b) for _, r, n, a, b in costs if (r, n) == (rounds, size)]
            assert len(subset) == (24 if rounds == 23 else 4)
            totals = list(map(sum, zip(*(r[1] for r in subset), strict=True)))
            wins = [sum(v[j] < v[0] for _, v in subset) for j in range(7)]
            decisions = [sum(b == (v[j] < v[0]) for b, v in subset) for j in (3, 4)]
            groups.append(
                [
                    rounds,
                    size,
                    len(subset),
                    sum(a for a, _ in subset),
                    totals,
                    wins,
                    decisions,
                ]
            )
        out.append({"groups": groups, "jobs": costs, "wall": wall})
    return out


def async_prices(t, z):
    from .mailquotes import NOW, POST, REVISED, decisions

    b, e, build, internal = t["build"]
    host(b, e, build)
    assert build >= internal[0] >= internal[1] > 0
    assert len(t["workers"]) == len(t["immediate"]) == 6 and len(t["overlap"]) == 5
    same(z["now"], list(NOW), "leases")
    same(z["post"], list(POST), "posted")
    same(z["revision"], list(REVISED), "edits")
    answer = []
    parallel = []
    updates = []
    totals = []
    gains = []
    for i, (job, rent) in enumerate(zip(t["workers"], NOW, strict=True)):
        start, end, wall, data = job
        prep, load, compare, rows, internal = data
        host(start, end, wall)
        assert [x[-1] for x in rows] == expected()[:36]
        for x in rows:
            clocks(x, 5)
        py, c, *_ = map(sum, zip(*rows, strict=True))
        assert wall >= internal >= prep + load + compare + py + c
        x, y = t["immediate"][i]
        assert y > x
        if i < len(POST):
            s, f, a, b = t["overlap"][i]
            assert s <= a < b and f - s >= wall
            # Lower bound after deducting all work outside the worker.
            overlap = max(0, min(f, b) - max(s, a) - (f - s - wall))
            parallel.append(overlap)
            updates.append(b - a)
        result = decisions(i, rent, POST[i - 1] if i else 3000)
        answer.append(result)
        saving = py - c - load - rent * 10**6
        gains.append(saving)
        price = [
            0,
            updates[i - 1] if i else 0,
            (updates[i - 1] if i else 0) + (y - x) * int(i in REVISED),
            y - x,
        ]
        totals.append(
            [
                [
                    q,
                    r,
                    max(0, saving) - pick * saving + q * 10**6 * COST,
                    max(0, saving) - pick * saving + price[k],
                ]
                for k, (pick, q, r) in enumerate(result)
            ]
        )
    same(answer, z["decisions"], "asynchronous predictions")
    return {
        "build": build,
        "gains": gains,
        "policies": [
            list(map(sum, zip(*g, strict=True))) for g in zip(*totals, strict=True)
        ],
        "overlap": parallel,
        "lag": updates,
    }


def check(name, receipt):
    t = json.loads(Path(receipt).read_text())
    z = past(55, name)
    return {"quotes": display, "mailquotes": async_prices, "predecessors": exchange}[
        name
    ](t, z)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=("quotes", "predecessors", "mailquotes"))
    parser.add_argument("receipt", type=Path)
    opt = parser.parse_args()
    print(json.dumps(check(opt.name, opt.receipt), indent=2))


if __name__ == "__main__":
    main()

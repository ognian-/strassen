"""Reconstruct the physical LVI deployment bills and validate both native timers."""

import argparse
import json
from itertools import product
from pathlib import Path

from ..fiftyfive._deployment import occupancy, priced
from ..fiftyfive.quotes import expected
from ..fiftyfour._repeat_physical import clocks, host, same
from ..fortyseven.common import past
from .menuclock import CALLS, CHANGES, offer
from .menugame import loss


def sumrows(rows):
    return list(map(sum, zip(*rows, strict=True)))


def menus(t, z):
    same(z["sizes"], expected(), "LIII encoded sizes")
    same(
        z["script"],
        [
            [n, list(offer(i, True)) if i else None, i in CHANGES, list(offer(i))]
            for i, n in enumerate(CALLS)
        ],
        "frozen script",
    )
    assert (
        len(t["workers"]) == len(t["read"]) == 9
        and len(t["build"]) == 10
        and len(t["overlap"]) == 8
    )
    for start, end, wall, data in t["build"]:
        host(start, end, wall)
        clocks(data, 3)
        assert wall >= data[0] >= data[1]
    result = []
    pairs = []
    for i, (workers, n) in enumerate(zip(t["workers"], CALLS, strict=True)):
        assert len(workers) == 2
        a, b = t["read"][i]
        clocks([a, b], 2)
        assert b > a
        ledger = []
        for j, (start, end, wall, data) in enumerate(workers):
            host(start, end, wall)
            assert start[0] >= t["build"][i + 1][1][0] and (
                i == 8 or end[0] <= t["build"][i + 2][0][0]
            )
            prep, load, test, bill, work = data
            clocks([prep, load, test, work], 4)
            assert len(bill) == n
            for row, goal in zip(bill, z["sizes"][:n], strict=True):
                clocks(row, 5)
                assert row[-1] == goal
            py, c, pc, cc, _ = sumrows(bill)
            assert wall >= work >= py + c + prep + load + test
            build = t["build"][i + 1][2] if j else 0
            ledger.append(
                [
                    py,
                    c,
                    load,
                    build,
                    py - c - load - build,
                    pc,
                    cc,
                    occupancy(start, end, t["threads"]),
                ]
            )
        overlap = max(0, min(s[1][0] for s in workers) - max(s[0][0] for s in workers))
        assert not overlap or i % 2
        pending = 0
        if i:
            s, f, x, y = t["overlap"][i - 1]
            assert s <= x < y and b > a >= y
            pending = y - x
            previous = t["workers"][i - 1]
            assert f - s >= max(item[2] for item in previous)
            # At least this much of the read overlapped one particular child.
            # Only time *inside* the child's wall clock is counted here.
            bounds = [max(0, min(y, f) - max(x, s) - (f - s - w[2])) for w in previous]
            # In a serial pair the two wall intervals are disjoint.
            # No conversion between the two clock origins is needed.
            busy = sum(w[2] for w in previous) if i % 2 else max(w[2] for w in previous)
            assert f - s >= busy
            pairs.append(
                [pending, max(0, min(y, f) - max(x, s) - (f - s - busy)), *bounds]
            )
        result.append([n, ledger, overlap, pending, b - a])
    summaries = []
    for n in sorted(set(CALLS)):
        for j in (0, 1):
            trials = [r[j] for m, r, *_ in result if m == n]
            summaries.append([n, j, sumrows(trials), sum(v[4] > 0 for v in trials)])
    game = past(56, "menugame")["modes"]
    plans = [
        (mode, b, i, r[i])
        for mode, rows in game.items()
        for r in rows
        for b in [r[0]]
        for i in [4, 7]
    ]
    for name in ("fixed", "defer"):
        plan = []
        for i, n in enumerate(CALLS):
            a = (
                0
                if name == "defer"
                else min(range(3), key=lambda j, n=n: loss(n, offer(0), j))
            )
            plan.append([0, 0, 0, 0, a, 0, loss(n, offer(i), a), 0])
        plans.append((name, 0, 0, plan))
    charges = []
    for mode, b, j, plan in plans:
        costs = []
        for i, (step, r) in enumerate(zip(plan, result, strict=True)):
            mask, p, q, v, a, fees, forecast, _ = step
            n, pair, _, early, now = r
            assert fees == 40 * mask.bit_count() + 35 * p + 100 * q + 70 * v
            assert forecast == fees + loss(n, offer(i), a)
            real = (40 * mask.bit_count() + 70 * v) * 10**6 + early * p + now * q
            fixed = fees * 10**6
            common = (pair[0][0] + pair[1][0]) / 2
            row = [p, q, forecast, fixed, real]
            for ref in (None, common):
                values = [
                    0,
                    *[
                        (py if ref is None else ref) - c - load - f * 10**6
                        for (py, c, load, *_), f in zip(pair, offer(i), strict=True)
                    ],
                ]
                gap = max(values) - values[a]
                d = [
                    0,
                    *[
                        g - (50 * n - 1 - f) * 10**6
                        for g, f in zip(values[1:], offer(i), strict=True)
                    ],
                ]
                assert gap + fixed <= forecast * 10**6 + max(d) - min(d)
                row.extend([gap + fixed, gap + real])
            costs.append(row)
        charges.append([mode, b, j, sumrows(costs)])
    return {
        "runs": result,
        "summary": summaries,
        "overlap": pairs,
        "build": [t["build"][0][2], sum(s[2] for s in t["build"][1:])],
        "costs": charges,
    }


def triples(t, z):
    clocks(t["binary"], 2)
    assert len(t["runs"]) == 2 and len(z) == 28
    out = []
    for start, end, wall, graphs in t["runs"]:
        host(start, end, wall)
        costs = []
        for (case, r, blocks), (bfs, jet, *pairs) in zip(z, graphs, strict=True):
            clocks([bfs, jet], 2)
            assert len(pairs) == len(blocks) == 4
            for i, (B, T) in enumerate(zip(blocks, pairs, strict=True)):
                sample, setup, skip, jobs = T
                assert len(setup) == 5 and len(jobs) == 6 and B[-1][1] == B[-1][-1]
                clocks(jobs[-1], r - 22)
                clocks(setup, 5)
                base = priced(
                    [*B[:-1], B[-1][:-1]],
                    [sample, setup[:4], skip, jobs[:5]],
                    r,
                    bfs,
                    jet,
                )
                packed = sum(skip) + setup[-1] + sum(jobs[-1])
                costs.append([case, r, i, B[0], [*base, packed]])
        groups = []
        for order, rounds in product(range(4), (23, 27)):
            q = [v for case, r, i, n, v in costs if i == order and r == rounds]
            assert len(q) == (24 if rounds == 23 else 4)
            groups.append(
                [
                    order,
                    rounds,
                    sumrows(q),
                    [sum(v[-1] < v[j] for v in q) for j in range(7)],
                ]
            )
        out.append(
            {
                "groups": groups,
                "jobs": costs,
                "wall": wall,
                "total": sumrows([r[-1] for r in costs]),
            }
        )
    return {"binary": t["binary"], "runs": out}


def check(name, receipt):
    t = json.loads(Path(receipt).read_text())
    return {"menuclock": menus, "tripleclock": triples}[name](t, past(56, name))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=("menuclock", "tripleclock"))
    parser.add_argument("receipt", type=Path)
    opt = parser.parse_args()
    print(json.dumps(check(opt.name, opt.receipt), indent=2))


if __name__ == "__main__":
    main()

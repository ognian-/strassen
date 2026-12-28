"""Reprice the one active cell after reordering the physical requests."""

import json
from bisect import bisect_left
from collections import Counter
from itertools import permutations
from pathlib import Path

from ..fiftyfour import visits
from ..fiftyfour.common import old
from .latedebt import peak

REQUIRES = ("latedebt",)
CELL = 53


def population():
    chart = next(r for r in old("releases") if r["t"] == 12 and r["sign"] == 1)
    dates = chart["dates"]
    missing = dates[-1] + 1
    clock = {}
    counts = [0] * 8
    for i in range(CELL, 3**12, 81):
        a = b = missing
        x = 6 * i + 3
        for t in range(missing):
            if x == 1:
                a = t
                break
            if x == 5:
                b = t
            x = 3 * x + 1 if x % 2 else x // 2
        if min(a, b) < missing:
            clock[i] = a, b
    for a, b, d, j, n in chart["plan"]:
        assert (a - b) % 3**d == 0 and (a - b) % 3 ** (d + 1)
        if a == CELL:
            counts[2 * (j - 1)] += n
        if b == CELL:
            counts[2 * j - 1] += n
    types = {x: tuple(bisect_left(dates, t) for t in c) for x, c in clock.items()}
    return clock, types, counts


def advance(order, owners, types, counts, date):
    # The archived eligibility date remains attached to each request.
    rank = [2 * date + 1, 2 * date]
    proposal = owners.copy()
    misses = []
    for g in rank:
        left = counts[g]
        for x in order[g % 2]:
            if not left:
                break
            if proposal[x] == visits.FREE and visits.can(types[x], g):
                proposal[x] = g
                left -= 1
        misses.append(left)
    lower = sum(
        max(
            0,
            counts[g]
            - sum(
                a == visits.FREE and visits.can(types[x], g) for x, a in owners.items()
            ),
        )
        for g in rank
    )
    dual = []
    if any(misses):
        # Expose *all* old slots in the residual graph, including later dates.
        need = [counts[i] if i in rank else 0 for i in range(8)]
        full = rank if 7 in rank else [*rank, 7]
        proposal, _hist, dual = visits.improve(owners, types, need, full)
    moves = sorted(
        (x, g, proposal[x]) for x, g in owners.items() if visits.lost(g, proposal[x])
    )
    assert len(moves) >= lower
    assert all(visits.can(types[x], g) for x, g in proposal.items())
    before = Counter(owners.values())
    after = Counter(proposal.values())
    assert all(after[g] == (counts[g] if g in rank else before[g]) for g in range(8))
    return proposal, [misses, lower, len(moves), dual], moves


def solve(clock, types, counts, latest):
    orders = [
        sorted(clock, key=lambda x, role=role: (clock[x][role], x), reverse=latest)
        for role in range(2)
    ]
    rows = []
    worst = -1
    record = None

    def visit(prefix, owners, log, changes):
        nonlocal worst, record
        if len(prefix) == 4:
            fees = [a[2] for a in log]
            charge = [peak(fees, w) for w in range(3)]
            if charge[2][0] > worst:
                worst = charge[2][0]
                record = [prefix, changes]
            rows.append([prefix, log, charge])
            return
        for d in range(4):
            if d in prefix:
                continue
            p, row, moves = advance(orders, owners, types, counts, d)
            visit((*prefix, d), p, [*log, row], [*changes, moves])

    visit((), dict.fromkeys(clock, visits.FREE), [], [])
    assert [r[0] for r in rows] == list(permutations(range(4)))
    return {"rows": rows, "worst": record}


def run(times, inputs):
    batch = json.loads((Path(inputs) / "latedebt.json").read_text())["reserved"]
    clock, types, counts = population()
    result = [solve(clock, types, counts, flag) for flag in (False, True)]
    profiles = next(table for k, s, table in batch["policies"] if k == 12 and s == 1)
    comparison = []
    for latest in (False, True):
        base = next(y[3] for y in profiles if y[:2] == [1, latest])
        assert base == [z[2] for z in result[int(latest)]["rows"][0][1]]
        different = []
        for perm, row, prices in result[int(latest)]["rows"]:
            expected = peak([base[d] for d in perm], 2)[0]
            if expected != prices[2][0]:
                different.append([perm, expected, prices[2][0]])
        comparison.append(different)
    return {
        "need": counts,
        "ages": sorted(Counter(types.values()).items()),
        "orders": result,
        "transfer": comparison,
    }

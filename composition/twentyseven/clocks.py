"""Detection and correction on positive products of marked chart mixtures."""

from collections import Counter
from itertools import combinations, combinations_with_replacement
from time import perf_counter
import json

from .common import get, XXV
from ..twentysix import clocks as previous
from ..twentysix.clocks import S, channel, times_box, det
from ..twentyfive.clocks import mul


def pure_kernels(raw):
    # Cofactor vector of each 5 x 6 ternary quadratic table. Full rank
    # of the resulting quadratic is essential for positive products.
    out = []
    for ids, q, *_ in raw["compressed"]["five"]:
        a, b, c, d, e, f = q
        matrix = [[mul(a, 2), b, c], [b, mul(d, 2), e], [c, e, mul(f, 2)]]
        bound = det(matrix)
        assert bound[0] * bound[1] > 0
        out.append([ids, bound])
    return out


def quadratic(raw, index):
    i, g = index
    v = channel(raw["observations"], raw["bits"], i, g, True)
    return [
        times_box(v[j], v[k]) for j, k in combinations_with_replacement([0, 1, 4, 2], 2)
    ]


def certificate(matrix):
    # Retain row and column indices for each certified pivot. Stop when no
    # interval excludes zero. The upper bound is supplied separately.
    rows = list(range(len(matrix)))
    cols = list(range(10))
    table = [list(r) for r in matrix]
    out = []
    worst = S
    while cols:
        gap, i, j = max(
            (max(a, -b), i, j)
            for i, u in enumerate(table)
            for j, (a, b) in enumerate(u)
        )
        if gap <= 0:
            break
        worst = min(worst, gap)
        out.append([rows.pop(i), cols.pop(j)])
        pivot = table.pop(i)
        x, y = pivot.pop(j)
        inv = [S * S // y, -(-S * S // x)]
        for row in table:
            q = times_box(row.pop(j), inv)
            for k, (a, b) in enumerate(pivot):
                r, s = times_box(q, [a, b])
                c, d = row[k]
                row[k] = [c - s, d - r]
    return [len(out), worst, out]


def puncture(channels, bank, compressed, normalized=False):
    mixed = {t for t, g in channels if g}
    rows = [bank[k] for k in channels]
    summary = Counter()
    proofs = []
    for pair in combinations(range(len(rows)), 2):
        test = [row for i, row in enumerate(rows) if i not in pair]
        if normalized:
            # c_0 has product one by prior knowledge. It is not a
            # physical channel and cannot itself be corrupted.
            test.append(bank[0, 0])
        rank, slack, pivots = certificate(test)
        # When both omitted moments are untouched by marking, the lifted
        # ternary kernel survives. All other tables must be full rank.
        assert rank == (
            9 if compressed else 10 - int(all(j < 7 and j not in mixed for j in pair))
        ), (channels, pair, rank)
        summary[rank] += 1
        proofs.append([pair, rank, slack, pivots])
    return dict(channels=channels, ranks=[summary[9], summary[10]], proofs=proofs)


def menus():
    ordinary = [(i, 0) for i in range(7)]
    original = ordinary + [(0, 1)]
    for t in combinations(range(1, 7), 3):
        yield "new_times", original + [(i, g) for i in t for g in (1, 2)]
    for t in combinations(range(1, 7), 2):
        for label, gains in [("positive_times", (1, 2, 3)), ("replicated", (1, 1, 2))]:
            yield label, ordinary + [(i, g) for i in (0, *t) for g in gains]
    for t in combinations(range(1, 7), 5):
        yield "linear", original + [(i, 1) for i in t]
    # Alternative cost model with no compulsory baseline.
    for t in combinations(range(7), 5):
        yield "five", [(i, g) for i in t for g in range(3)]
    yield "five_repeated", [(i, g) for i in range(5) for g in (0, 0, 1, 1)]
    # Post hoc comparison, normalized strictly positive mixtures.
    for t in combinations(range(1, 7), 4):
        yield "four_normalized", [(i, g) for i in t for g in range(3)]
    yield (
        "four_normalized_repeated",
        [(i, g) for i in range(1, 5) for g in (0, 0, 0, 1, 1, 1)],
    )


def run(times, inputs):
    t0 = perf_counter()
    saved = previous.run({}, inputs)
    assert json.loads(json.dumps(saved)) == get("clocks")
    raw = get("clocks", XXV)
    kernels = pure_kernels(raw)
    times["kernels"] = perf_counter() - t0
    t0 = perf_counter()
    bank = {(i, g): quadratic(raw, (i, g)) for i in range(7) for g in range(4)}
    panels = {}
    # A two-copy repetition can lose the entire first ordinary row.
    # This leaves a table of rank at most eight by row duplication.
    rows = [(i, g) for i in range(1, 5) for g in (0, 0, 1, 1)][2:]
    control = certificate([bank[k] for k in rows] + [bank[0, 0]])
    assert control[0] == len(set(rows)) + 1 == 8
    for label, q in menus():
        panels.setdefault(label, []).append(
            puncture(
                q, bank, label.startswith(("four", "five")), label.startswith("four")
            )
        )
    times["deletions"] = perf_counter() - t0
    summary = {
        k: [len(v), sum(x["ranks"][0] for x in v), sum(x["ranks"][1] for x in v)]
        for k, v in panels.items()
    }
    return dict(
        legacy=[
            saved["minimum"],
            len(saved["unit"]["successful"]),
            len(saved["robust"]),
        ],
        precision=S,
        kernels=kernels,
        minimum=[3, 2, 6],
        double_repetition=control,
        linear=[5, 1, 5],
        panels=panels,
        summary=summary,
    )

"""One early comparison, exact late panels, and uncrossing serial calendars."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..fiftyfive._windows import Space, aggregate, bounds, spectrum, windows
from ..fiftyfive.windoworder import profiles, table
from ..fiftyfour._clauses import Table, unpack_words
from ..fiftyfour._cutcounts import Prefixes
from ..fiftyfour.countpanels import channels, check
from ..fiftythree._expiry import actual, physical
from ..fortyseven.common import past


def census():
    old = past(55, "windoworder")
    T = Table()
    K = [tuple(unpack_words(row[0], 4)) for row in old["decisions"]]
    H = [channels(table(s, T)) for s in K]
    P = Prefixes(14)

    @cache
    def panel(ids):
        truth = sorted({v for i in ids for v in H[i]})
        cuts, free, p, _nodes, hits = P.solve(truth)
        check(truth, p)
        return [cuts, list(free), [(i + 2, j + 2) for i, j in p], len(hits)]

    def query(ids, m):
        return panel(tuple(sorted({x for j, x in enumerate(ids) if m >> j & 1})))

    hist = Counter()
    lost = 0
    penalties = Counter()
    worst = {}
    peak = 0
    for overlap, j, bills, freq, windows_ in old["groups"]:
        if not overlap:
            continue
        n = sum(t[1] for t in freq)
        _, ids, _, answers, _, both = old["triples"][j]
        assert len(query(ids, 7)[2]) == len(both)
        early = max(len(query(ids, m)[2]) for m in [1, 2, 4])
        free = min(
            max(len(query(ids, m)[2]), len(query(ids, 7 - m)[2])) for m in [1, 2, 4]
        )
        possible = [m for m, *_ in answers if 0 < m < 7]
        cost = min(
            (max(len(query(ids, m)[2]), len(query(ids, 7 - m)[2])) for m in possible),
            default=len(both),
        )
        assert early <= free <= cost <= len(both)
        if cost > free:
            tag = old["triples"][j][2]
            penalties[tag, cost - free] += n
            if cost - free > worst.get("gap", 0):
                worst = {
                    "windows": windows_,
                    "code": j,
                    "gap": cost - free,
                    "literal": possible,
                    "bills": bills,
                    "panels": [[m, query(ids, m)[2]] for m in range(1, 8)],
                }
        lost += n * (free != cost)
        peak = max(peak, len(both) - cost)
        hist[len(both), cost, early] += n
    # Rebuild the three tables on the original six jobs before using the census.
    G = Space(6)
    W = [(0, 2, 1), (0, 5, 3)]
    classes = profiles(G, 66, {})
    masks = [G.simultaneous(*W), G.serial(*W, False), G.serial(*W[::-1], False)]
    ids = [
        K.index(aggregate(frozenset(spectrum(k) for k, f in classes.items() if z & f)))
        for z in masks
    ]
    _, _, kind, answers, _, _ = next(r for r in old["triples"] if r[1] == ids)
    bills = next(r[2] for r in old["groups"] if r[4] == [[66, 68, 1], [66, 71, 3]])
    return {
        "records": [[list(z), n] for z, n in sorted(hist.items())],
        "loss": lost,
        "penalties": [[s, d, n] for (s, d), n in sorted(penalties.items())],
        "worst": worst,
        "peak": peak,
        "kind": kind,
        "answers": answers,
        "bills": bills,
        "example": [[m, *query(ids, m)] for m in range(1, 8)],
    }


def edges():
    order, raw, *_ = physical()
    deps = []
    for j, v in enumerate(order):
        x, b, d = raw["ops"][v - 17]
        for y in [x] + ([b] if not d else []):
            if abs(y) >= 17 and order.index(abs(y)) >= 43:
                deps.append((order.index(abs(y)), j))
    return sorted(deps)


def valid(a, b, w):
    return sorted(a) == sorted(b) and all(
        lo <= x <= hi for x, (lo, hi) in zip(b, (bounds(w, q) for q in a), strict=True)
    )


def repair(path, moves, deps):
    assert len(moves) + 1 == len(path)
    assert all(valid(path[i], path[i + 1], w) for i, w in enumerate(moves))
    assert all(q[a] < q[b] for q in (path[0], path[-1]) for a, b in deps)
    out = [list(q) for q in path]
    log = []
    while True:
        t = next(
            ((i, a, b) for i, q in enumerate(out) for a, b in deps if q[a] > q[b]), None
        )
        if t is None:
            break
        i, a, b = t
        j = i
        while out[j][a] > out[j][b]:
            out[j][a], out[j][b] = out[j][b], out[j][a]
            j += 1
        assert all(valid(out[k], out[k + 1], moves[k]) for k in range(i - 1, j))
        log.append((i, j, a, b))
    return out, log


def crossing(n):
    total = 0
    for w in [
        (a, b, r) for a in range(n) for b in range(a + 1, n) for r in range(b - a + 1)
    ]:
        row = [set(range(l, h + 1)) for l, h in [bounds(w, i) for i in range(n)]]
        for i, j in combinations(range(n), 2):
            for u in row[i]:
                for v in row[j]:
                    if u > v:
                        assert v in row[i] and u in row[j]
                        total += 1
    return total


def calendars():
    D = edges()
    new = [(i, j) for i, j in D if j - i + 1 == 11]
    assert new == [(i, i + 10) for i in range(58, 64)]
    spans = sorted({j - i + 1 for i, j in D})
    windows11 = sum(1 for _ in windows(11))
    starts = []
    base = list(range(74))
    for a, b in new:
        bad = base[:]
        for i, j in [(a, a + 6), (b, a + 4)]:
            bad[i], bad[j] = bad[j], bad[i]
        end = bad[:]
        end[a], end[b] = end[b], end[a]
        repaired, log = repair([base, bad, end], [(a, b, 6), (a + 4, a + 6, 2)], D)
        assert len(log) == 1 and repaired[1] == end
        calls = actual(end)
        starts.append([a, b, log, [k for k, _ in calls]])
    # Noncontiguous support. Swapping 43 and 46 is forced to supply the
    # desired last job at position 43, which the second window cannot touch.
    q = base[:]
    q[43], q[46] = q[46], q[43]
    end = q[:]
    end[43], end[45] = end[45], end[43]
    assert valid(q, end, (45, 46, 1)) and q[43] > q[45]
    assert all(end[i] < end[j] for i, j in D) and not valid(base, end, (45, 46, 1))
    actual(end)
    return {
        "edges": D,
        "widths": spans,
        "span11": windows11,
        "placements": 21,
        "reversed_pairs": [[n, crossing(n)] for n in spans],
        "examples": starts,
        "with_hole": end[43:47],
    }


def run(times, inputs):
    return {"hints": census(), "serial": calendars()}

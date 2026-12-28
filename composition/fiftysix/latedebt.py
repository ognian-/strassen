"""Legal exchange versus endpoint distance, and two reserved writes."""

from collections import Counter, deque
from itertools import combinations, permutations, product

from ..fiftyfive.debt import CASES
from ..fiftyfour.common import past

SMALL = ((52, 77, 107, 130, 149, 176), (189, 232, 260, 292, 319, 338))
WITNESS = ((70, 44, 78, 77, 79, 71, 80, 80), (61, 17, 76, 74, 79, 71, 80, 80))


def distance(p, q):
    f = dict(zip(p, q, strict=True))
    count = 0
    while f:
        v = next(iter(f))
        count += 1
        while v in f:
            v = f.pop(v)
    return len(p) - count


def survey(case, d, e):
    X, Y = case
    n = len(X)
    L = [
        [next((z for z in range(d) if (a - b) % 3 ** (z + 1)), d) for b in Y] for a in X
    ]
    goal = sorted(list(range(d)) * (n // d))
    first = sorted(list(range(d)) * (e // d))

    def scores(p):
        return sorted(L[j][x] for j, x in enumerate(p))

    S = [
        p + q
        for p in permutations(range(e))
        if scores(p) == first
        for q in permutations(range(e, n))
    ]
    A = {p: scores(p) for p in permutations(range(n))}
    targets = sorted(p for p, r in A.items() if r == goal)
    bins = Counter((A[p].count(d), min(distance(p, q) for q in targets)) for p in S)
    counts = []
    for debt, floor in product(range(2), repeat=2):
        allowed = {
            p
            for p, t in A.items()
            if t.count(d) <= debt
            and (not floor or all(t.count(i) >= e // d for i in range(d)))
        }
        todo = deque(targets)
        parent = dict.fromkeys(targets)
        length = dict.fromkeys(targets, 0)
        unseen = set(S) - set(targets)
        while todo and unseen:
            u = todo.popleft()
            p = list(u)
            for i, j in combinations(range(n), 2):
                p[i], p[j] = p[j], p[i]
                q = tuple(p)
                p[i], p[j] = p[j], p[i]
                if q not in length:
                    length[q] = length[u] + 1
                    parent[q] = u
                    unseen.discard(q)
                    if q in allowed:
                        todo.append(q)
        rules = []
        for strict in (True, False):
            opts = [
                (length[p], p)
                for p in S
                if p in length and (not strict or d not in A[p])
            ]
            if not opts:
                rules.append(
                    [-2 if not any(d not in A[p] for p in S) and strict else -1, []]
                )
                continue
            cost, p = min(opts)
            trail = []
            while p is not None:
                trail.append(p)
                p = parent[p]
            assert len(trail) == cost + 1
            if not floor and not debt:
                assert cost == min(j for (h, j) in bins if h <= 1 - int(strict))
            rules.append([cost, trail])
        counts.append([debt, floor, rules])
    return {
        "x": X,
        "y": Y,
        "layers": d,
        "early": e,
        "sources": len(S),
        "targets": len(targets),
        "bins": sorted([h, j, v] for (h, j), v in bins.items()),
        "paths": counts,
    }


def family(p, h):
    X = [8] * p + [7] * p + [2] * p
    Y = [7] * (p // 2) + [5] * (p // 2) + [0] * p + [2] * p
    start = list(range(3 * p))
    for j in range(h, p):
        start[p + j], start[2 * p + j] = start[2 * p + j], start[p + j]
    row = start.copy()
    steps = []

    def record():
        tab = Counter(
            2 if x == Y[j] else int(x % 3 == Y[j] % 3)
            for x, j in zip(X, row, strict=True)
        )
        assert tab[0] >= p // 2 and tab[1] >= p // 2
        if steps:
            assert tab[2] <= max(0, h - 1)
        return [tab[j] for j in range(3)]

    logs = [record()]
    for j in range(p):
        for i, k in [(j, 2 * p + j)] + ([] if j < h else [(j, p + j)]):
            row[i], row[k] = row[k], row[i]
            steps.append((i, k))
            logs.append(record())
    assert logs[-1] == [3 * p // 2, 3 * p // 2, 0]
    assert len(steps) == distance(start, row) == 2 * p - h
    return [p, h, steps, logs]


def peak(fee, w):
    data = []
    for rest in product(*(range(1 + min(w, v)) for v in fee[:-1])):
        out = [f - r + p for f, r, p in zip(fee, (*rest, 0), (0, *rest), strict=True)]
        data.append((max(out), sum(rest), rest, out))
    return min(data)


def writeback():
    old = past(55, "debt")
    profiles = []
    for rec in old["four_dates"]:
        tests = []
        for role, reverse, fail, moves, changes, prev in rec["policies"]:
            run = [peak(moves, w) for w in range(3)]
            assert run[1][0] == prev[0][0]
            tests.append([role, reverse, fail, moves, run])
        profiles.append([rec["depth"], rec["sign"], tests])
    reorder = []
    for v in [(0, 3, 4, 0), (0, 0, 4, 0)]:
        for fees in sorted(set(permutations(v))):
            reorder.append([fees, peak(fees, 2)])
    return {"policies": profiles, "permutations": reorder, "trits": old["faults"]}


def run(times, inputs):
    rows = [survey(SMALL, 3, 3), survey(WITNESS, 4, 4)]
    for case, prev in zip(CASES, past(55, "debt")["proofs"], strict=True):
        row = survey(case, 4, 4)
        assert [x[0] for _, _, v in row["paths"][:2] for x in v] == prev["reverse"][
            "prices"
        ]
        rows.append(row)
    return {
        "profiles": rows,
        "construct": [family(p, h) for p in (2, 4, 8, 16) for h in range(3)],
        "reserved": writeback(),
    }

"""Pricing independent overwrite locations against persistent alerts."""

from collections import Counter
from itertools import combinations

from ..fiftyseven.choicesalarms import Verify, corners, legal, past, replay


def gaps(y, d):
    """Selectable free intervals preceding later required dates."""
    out = []
    pending = {}
    for j, (Y, D) in enumerate(zip(y, d, strict=True)):
        for b in list(pending):
            if not (Y & b):
                pending.pop(b)
            elif D & b:
                out.append((pending.pop(b), j, b.bit_length() - 1))
        q = Y & ~D
        while q:
            b = q & -q
            pending.setdefault(b, j)
            q -= b
    return sorted(out)


def paid(d, intervals):
    base = [v.bit_count() for v in d]
    full = [v + sum(x <= i < y for x, y, _ in intervals) for i, v in enumerate(base)]
    cuts = []
    for cap in range(max(base), max(full) + 1):
        chosen = set()
        for i, v in enumerate(full):
            active = [(y, j) for j, (x, y, _) in enumerate(intervals) if x <= i < y]
            r = v - cap - sum(j in chosen for _, j in active)
            if r > 0:
                free = sorted((y, j) for y, j in active if j not in chosen)
                assert len(free) >= r
                chosen.update(j for y, j in free[-r:])
        cuts.append([cap, sorted(chosen)])
    cost = sum(full)
    sums = [cost]
    for v in sorted((y - x for x, y, _ in intervals), reverse=True):
        cost -= v
        sums.append(cost)
    assert cost == sum(base)
    steps = []
    for h in range(1 + max((y - x for x, y, _ in intervals), default=0)):
        bill = [
            v + sum(max(y - h, x) <= i < y for x, y, _ in intervals)
            for i, v in enumerate(base)
        ]
        steps.append([h, max(bill), sum(bill)])
    return {
        "immediate": base,
        "persistent": full,
        "caps": cuts,
        "sums": sums,
        "steps": steps,
        "gaps": intervals,
    }


def route(S, moves, cap, source=1, target=2, prefix=False):
    ref = replay(S, source, target, cap, prefix, moves)
    ys = [S.sums(corners[source])]
    for k in moves:
        ys.append(ys[-1] ^ (1 << k if isinstance(k, int) else 0))
    ds = [S.diagnostic(y, cap, prefix) for y in ys]
    p = paid(ds, gaps(ys, ds))
    assert p["persistent"] == [z[-1] for z in ref]
    return p


def run(times=None, inputs=None):
    S = Verify()
    old = past(57, "choicesalarms")
    charts = []
    for cap in (1016, 1017, 1018, 1019, 1020, 1021, 1024):
        names = sorted({t for D, _, _ in S.terms for t in D})

        def avail(W, cap=cap):
            return S.p.base - sum(v for D, _, v in S.terms if D <= set(W)) <= cap

        legal3 = [W for W in combinations(names, 3) if legal(W) and avail(W)]
        q = [route(S, row[2], cap) for row in old["scripts"]]
        charts.append([cap, len(legal3), q])
    v = route(S, past(56, "shortmoves")["scripts"][old["detour"][0]], 1021, 2, 3, True)
    assert not v["gaps"] and sum(v["sums"]) == 0
    return {
        "planes": charts,
        "control": v,
        "end": Counter(j - i for i, j, b in charts[0][2][0]["gaps"]),
    }

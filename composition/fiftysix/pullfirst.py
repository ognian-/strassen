"""Advance a common set of load instructions across the selector, at unchanged prices."""

import json
from itertools import chain, combinations

import numpy as np

from ..fiftyfive.orderbank import LIFTS, boundaries, build, literal, program, scenarios
from ..fiftyfour.common import past

REQUIRES = ("latebranch",)


def maximize(n, costs):
    eligible = tuple(i for i in range(n) if all(r[i] <= b for r, b in costs.items()))
    # Keep one tightest restriction for each distinct nontrivial left side.
    unique = {}
    for raw, price in costs.items():
        w = tuple(raw[j] for j in eligible)
        if sum(w) > price:
            unique[w] = min(price, unique.get(w, price))
    visited = 0
    best = ()

    def rec(taken, left, rows):
        nonlocal visited, best
        visited += 1
        if not rows:
            if len(taken) + len(left) > len(best):
                best = taken + left
            return
        keep = tuple(i for i in left if all(row[i] <= b for row, b in rows))
        if len(keep) + len(taken) <= len(best):
            return
        test = []
        bound = len(keep)
        pivot = None
        for row, b in rows:
            fees = sorted(row[i] for i in keep)
            if sum(fees) <= b:
                continue
            test.append((row, b))
            fits = 0
            c = b
            for z in fees:
                if z > c:
                    break
                fits += 1
                c -= z
            if fits < bound:
                pivot = max(keep, key=lambda i: row[i])
                bound = fits
        if bound + len(taken) <= len(best):
            return
        if pivot is None:
            best = taken + keep
            return
        future = tuple(i for i in keep if i != pivot)
        rec(taken, future, test)
        if bound + len(taken) > len(best):
            rec(taken + (pivot,), future, [(row, b - row[pivot]) for row, b in test])

    rec((), tuple(range(len(eligible))), list(unique.items()))
    return eligible, sorted(eligible[j] for j in best), len(unique), visited


def prices(pre, end, W, orders, split, case, replay=None):
    extra, fixture, a, b, plan = case
    assert plan["prefix"] == 0
    cap = np.array([a] * split + [b] * (W.shape[1] - split))
    selected = np.arange(W.shape[1])
    live = set(chain.from_iterable(pre)) | end
    loads = [i for i in range(len(pre)) if not pre[i] and i in live]
    L = W[loads].T
    cases = []
    costs = {}

    def insert(Q, H):
        full = Q.sum(axis=1) > H
        for row, v in zip(Q[full].tolist(), H[full].tolist(), strict=True):
            r = tuple(row)
            costs[r] = min(costs.get(r, v), v)

    insert(L, cap)
    right = np.isin(selected, plan["selector"])
    for take, (r, g, j, _) in zip((~right, right), plan["pair"], strict=True):
        p, e, o = literal(pre, end, orders[r], g, j)
        X = W if g < 0 else np.vstack([W, W[g]])
        table = np.asarray([X[list(q)].sum(axis=0) for q in boundaries(p, e, o)])[
            :, take
        ]
        costs_left = cap[take] - table
        assert np.min(costs_left) >= 0
        pos = np.array([o.index(h) for h in loads])
        index = 0
        for t in sorted(pos):
            if index < t:
                fee = L[take] * (pos >= t)[None, :]
                insert(fee, costs_left[index:t].min(axis=0))
            index = t
        cases.append((take, p, e, o, X))
    F, J, count, work = maximize(len(loads), costs)

    def verify(chosen):
        G = [loads[j] for j in chosen]
        cost = np.zeros(len(selected), dtype=np.int64)
        for mask, p, e, o, X in cases:
            order = G + [i for i in o if i not in G]
            stages = list(boundaries(p, e, order))
            assert not G or stages[len(G) - 1] == set(G)
            top = np.max([X[list(q)].sum(axis=0) for q in stages], axis=0)
            cost[mask] = top[mask]
        excess = int(max(cost - cap))
        direct = max(
            (sum(row[j] for j in chosen) - v for row, v in costs.items()), default=0
        )
        assert max(0, direct) == max(0, excess)
        return [int(max(cost[:split])), int(max(cost[split:])), max(0, excess)]

    safe = verify(J)
    joint = verify(F)
    assert safe[2] == 0 and bool(joint[2]) == (len(F) > len(J))
    if replay is not None:
        replay.append((loads, costs, verify))
    return [
        extra,
        fixture,
        a,
        b,
        len(loads),
        [loads[j] for j in F],
        [loads[j] for j in J],
        safe,
        joint,
        count,
        work,
    ]


def run(times, inputs):
    panel = json.loads((inputs / "latebranch.json").read_text())
    out = {}
    common = {}
    for code, raw in past(55, "orderbank").items():
        replay = []
        cfg = program(*build(LIFTS[code]))
        for k in ("0", "1"):
            pre, end, names, W = scenarios(cfg, int(k))
            out[code + k] = [
                prices(pre, end, W, raw["orders"], len(names[0]), case, replay)
                for case in panel["groups"][code + k]
            ]
        rows = out[code + "0"] + out[code + "1"]
        U = sorted(set.intersection(*(set(r[5]) for r in rows)))
        assert len(U) == 6
        F = [
            [
                q
                for q in combinations(U, k)
                if all(
                    sum(v[ids.index(x)] for x in q) <= b
                    for ids, c, _ in replay
                    for v, b in c.items()
                )
            ]
            for k in range(len(U) + 1)
        ]
        opt = next(G for G in F[::-1] if G)
        actual = [
            [f([ids.index(x) for x in opt[0]]), f([ids.index(x) for x in U])]
            for ids, _, f in replay
        ]
        assert all(not a[2] for a, b in actual)
        common[code] = [U, list(map(len, F)), opt, actual]
    return {"groups": out, "common": common}

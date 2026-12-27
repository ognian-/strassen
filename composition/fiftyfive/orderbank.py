"""One repeated arithmetic instruction in an installed order on both edited fixtures."""

import json
from itertools import combinations_with_replacement, pairwise
from pathlib import Path

import numpy as np

from .. import residuals
from ..fiftyfour._live import boundaries, cut, impossible
from ..fiftyfour.livecuts import LIFTS, build, instance, program


def scenarios(cfg, keep):
    all = []
    for small in [False, True]:
        p, end, _, v = instance(cfg, small, keep)
        samples = [("base", v)] + [
            (letter + str(step), v | {letter: x + step})
            for letter, x in v.items()
            if letter != "k"
            for step in (1, -1)
            if x + step >= 0
        ]
        vals = []
        for action, u in samples:
            z = cfg[0].run(u)
            assert tuple(z[i] for i in cfg[1]) == residuals.constraints(
                tuple(u.values())
            )
            vals.append([1 + max(1, abs(int(x)).bit_length()) for x in z])
        all.append(([k for k, u in samples], vals))
    return (
        p,
        end,
        [a for a, b in all],
        np.asarray([z for a, b in all for z in b], np.int64).T.copy(),
    )


def variants(pre, end, order, W):
    n = len(order)
    start = {g: i for i, g in enumerate(order)}
    uses = [
        [i for i, x in enumerate(order) if g in pre[x]] + [n] * (g in end)
        for g in range(n)
    ]
    base = np.array([W[list(s)].sum(axis=0) for s in boundaries(pre, end, order)])
    yield -1, 0, base.max(axis=0)
    for g, dates in enumerate(uses):
        if not pre[g] or len(dates) < 2:
            continue
        lasts = [(max([start[x], *uses[x]]), x) for x in sorted(pre[g])]
        for first, last in pairwise(dates):
            for j in range(first + 1, last + 1):
                y = base.copy()
                y[first + 1 : j] -= W[g]
                extra = sum(
                    (W[x] for l, x in lasts if l < j),
                    start=np.zeros(W.shape[1], dtype=np.int64),
                )
                for l, x in lasts:
                    y[l + 1 : j] += W[x]
                ins = extra + (
                    base[j] - W[order[j]] if j < n else W[list(end)].sum(axis=0)
                )
                yield g, j, np.maximum(y.max(axis=0), ins)


def literal(pre, end, order, g, j):
    if g < 0:
        return pre, end, order
    n = len(pre)
    later = set(order[j:])
    assert g in order[:j] and pre[g]
    # The duplicate is assigned a new integer label, without imposing index order.
    P = [{n if k in later and x == g else x for x in t} for k, t in enumerate(pre)]
    return [*P, pre[g]], {n if x == g else x for x in end}, [*order[:j], n, *order[j:]]


def replay(pre, end, order, g, j, W):
    p, e, o = literal(pre, end, order, g, j)
    if g >= 0:
        W = np.vstack((W, W[g]))
    return np.max([W[list(s)].sum(axis=0) for s in boundaries(p, e, o)], axis=0)


def frontier(data, m, selector):
    # Componentwise improvement across *all* edited samples preserves every offer.
    V = []
    for desc, q in data:
        if any(np.all(v <= q) for _, v in V):
            continue
        V = [(d, v) for d, v in V if not np.all(v >= q)]
        V.append((desc, q))
    result = {}
    for i, k in combinations_with_replacement(range(len(V)), 2):
        if not selector and i != k:
            continue
        u, w = V[i][1], V[k][1]
        q = np.minimum(u, w)
        key = int(q[:m].max()), int(q[m:].max())
        choice = [V[i][0]] + ([V[k][0]] if k != i else [])
        if key not in result or len(choice) < len(result[key][0]):
            result[key] = [choice, np.flatnonzero(u > w).tolist(), int(q[0]), int(q[m])]
    F = []
    for (a, b), x in sorted(result.items()):
        if not F or F[-1][1] > b:
            F.append([a, b, *x])
    return len(V), F


def lower(pre, end, W, certs):
    # Free the duplicated vertex forever. Every physically repeated computation
    # then projects to a valid ordinary order of no greater memory.
    users = [sum(x in a for a in pre) + int(x in end) for x in range(len(pre))]
    G = [x for x, p in enumerate(pre) if p and users[x] >= 2]
    base = []
    relaxed = []
    pins = []
    assert impossible(pre, [[0, *v] for v in certs])

    def bound(w):
        return min(cut(pre, end, w, i, b, c)[0] for i, b, c in certs)

    for z in W.T:
        w = list(map(int, z))
        base.append(bound(w))
        pins.append(sum(w[i] for i in end))
    # Fix the actual scenario determining the strongest unrelaxed certificate.
    i = base.index(max(base))
    w = list(map(int, W[:, i]))
    for g in G:
        relaxed.append([g, bound([0 if x == g else v for x, v in enumerate(w)])])
    return [
        max(pins),
        max(base),
        max(max(pins), min(r[1] for r in relaxed)),
        i,
        relaxed,
    ]


def run(times, inputs):
    d = Path(__file__).parent.parent / "fiftyfour"
    records = json.loads((d / "_jointcuts.json").read_text())
    single = json.loads((d / "_livecuts.json").read_text())
    out = {}
    for code in ("15", "16"):
        cfg = program(*build(LIFTS[code]))
        orders = [list(range(len(cfg[0].nodes)))]
        for k, r in single.items():
            if k.startswith(code) and r[1] not in orders:
                orders.append(r[1])
        for k, r in records.items():
            if k.startswith(code):
                for _, _, o in r[0]:
                    if o not in orders:
                        orders.append(o)
        bank = {}
        for keep in (0, 1):
            p, e, names, W = scenarios(cfg, keep)
            m = len(names[0])
            assert list(map(len, names)) == [44, 42]
            pool = []
            orig = []
            n = 0
            for i, o in enumerate(orders):
                for g, j, q in variants(p, e, o, W):
                    pool.append(([i, g, j], q))
                    if g < 0:
                        orig.append(pool[-1])
                        n += 1
            X = []
            for items in (orig, pool):
                for paid in (False, True):
                    size, F = frontier(items, m, paid)
                    for a, b, opts, sel, large, small in F:
                        vals = [replay(p, e, orders[i], g, j, W) for i, g, j in opts]
                        z = vals[0].copy()
                        z[sel] = vals[-1][sel]
                        assert np.array_equal(z, np.min(vals, axis=0))
                        assert [a, b, large, small] == [
                            max(z[:m]),
                            max(z[m:]),
                            z[0],
                            z[m],
                        ]
                    X.append([size, F])
            bounds = [
                lower(p, e, T, single[code + str(j) + str(keep)][2])
                for j, T in enumerate((W[:, :m], W[:, m:]))
            ]
            bank[keep] = {"bounds": bounds, "offers": len(pool), "results": X}
        out[code] = {"orders": orders, "names": names, "bank": bank}
    return out

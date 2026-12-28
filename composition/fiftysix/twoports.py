"""Recompute two crossing results at their receiving parents, on one or two edges."""

from collections import Counter
from functools import cache
from itertools import combinations

import numpy as np

from ..fiftyfive.reeval import (
    ALL,
    AXES,
    OBS,
    codes,
    exterior,
    histories,
    mismatch,
    nodes,
    partition,
    parts,
    read,
    schemes,
    veto,
)
from ..fiftyfour.common import past


def tree(W):
    """Threshold DP. Gate ties on a fixed edge are not counted as new placements."""

    @cache
    def solve(s, k):
        opt = 10**6
        for e in range(k + 1):
            v = W[s][e][0] if s != ALL else (0 if e == 0 else 10**6)
            if not parts(s):
                opt = min(opt, v)
            else:
                for x, y in parts(s):
                    for j in range(k - e + 1):
                        opt = min(opt, max(v, solve(x, j), solve(y, k - e - j)))
        return opt

    out = []
    for bound in range(3):
        cap = solve(ALL, bound)
        if cap >= 10**6:
            out.append(None)
            continue

        @cache
        def count(s, k, cap=cap):
            n = 0
            demo = None
            for e in range(k + 1):
                if s == ALL and e:
                    continue
                if s != ALL and W[s][e][0] > cap:
                    continue
                row = [[s, W[s][e][1]]] if e else []
                if not parts(s):
                    if k == e:
                        n += 1
                        demo = [s, row]
                    continue
                for a, b in parts(s):
                    for i in range(k - e + 1):
                        u, x = count(a, i)
                        v, y = count(b, k - e - i)
                        if u and v:
                            n += u * v
                            if demo is None:
                                demo = [[x[0], y[0]], x[1] + y[1] + row]
            return n, demo

        r = [count(ALL, i) for i in range(bound + 1)]
        T, E = next(y for n, y in r if n)
        edits = dict(E)
        assert cap == max(W[s][len(edits.get(s, ()))][0] for s in nodes(T)[:-1])
        out.append([cap, sum(n for n, _ in r), T, E])
        count.cache_clear()
    return out


def evaluate(cfg, env, target, wits, wanted):
    G, R, A = cfg
    y = G.run(env)
    live = 0
    for j in R + A:
        live |= G.support[j]
    su = {}
    users = {}
    width = {}
    for i, (op, *arg) in enumerate(G.nodes):
        if not live >> i & 1:
            continue
        users[i] = set()
        if op == "load":
            z = arg[0]
            su[i] = 1 << AXES.index(z) if isinstance(z, str) and z in AXES else 0
        else:
            p, q = arg
            su[i] = su[p] | su[q]
            users[p].add(i)
            users[q].add(i)
        if su[i]:
            a = np.abs(y[i])
            assert np.max(a) < 1 << 60
            width[i] = 2 + np.searchsorted(1 << np.arange(1, 61), a, side="right")
    for i, q in zip(R, read(env), strict=True):
        assert np.all(y[i] == q)
    counters = Counter()
    witness = {}
    profiles = [{} for _ in range(4)]
    options = {}
    controlled = {}
    for S in range(1, ALL):
        owned = {i for i in width if not su[i] & ~S}
        links = {i for i in owned if i in R or users[i] - owned}
        reps = sorted(i for i in links if G.nodes[i][0] != "load")
        J = exterior(S)[:, 0]
        X = sum((width[i][J] for i in links), start=np.zeros(len(J), np.int64))
        best = [[(10**6, None)] * 3 for _ in range(4)]
        labels = {}
        for size in range(3):
            for omit in combinations(reps, size):
                need = {i for g in omit for i in G.nodes[g][1:] if su[i]}
                pins = (links | need) - set(omit)
                assert pins <= owned
                # Actual DAG labels, including dependencies between the two repeats.
                got = set(pins)
                for g in omit:
                    op, p, q = G.nodes[g]
                    assert all(not su[x] or x in got for x in (p, q))
                    assert np.all(
                        y[g]
                        == (
                            y[p] * y[q]
                            if op == "*"
                            else y[p] + y[q]
                            if op == "+"
                            else y[p] - y[q]
                        )
                    )
                    got.add(g)
                assert got >= links
                load = X.copy()
                for g in omit:
                    load -= width[g][J]
                for i in pins - links:
                    load += width[i][J]
                score = int(load.max())
                flags = 1
                for t in range(size):
                    flags |= labels.get(omit[:t] + omit[t + 1 :], 1)
                if flags < 15:
                    col = codes(np.stack([y[i][J] for i in sorted(pins)], axis=1))
                    for j, k in enumerate(OBS, 1):
                        if flags >> j & 1:
                            continue
                        pair = mismatch(col, target[S][j - 1])
                        if pair is None:
                            flags |= 1 << j
                        elif size == 2 and k not in witness:
                            witness[k] = [S, omit, *veto(S, pair, wits[j - 1], k, env)]
                labels[omit] = flags
                counters[size, flags] += 1
                if len(omit) == 2 and need & set(omit):
                    counters[3, flags] += 1
                if wanted:
                    options[S, omit] = [
                        score,
                        flags,
                        sorted(need),
                        sorted(pins - links),
                    ]
                    if size == 1 and omit[0] in wanted:
                        v = controlled.setdefault(omit[0], [])
                        v.append(
                            [
                                S,
                                int(X.max()),
                                score,
                                flags,
                                sorted(need),
                                sorted(pins - links),
                            ]
                        )
                for j in range(4):
                    if flags >> j & 1 and score < best[j][size][0]:
                        best[j][size] = (score, omit)
        for j in range(4):
            profiles[j][S] = best[j]
    plans = [tree(t) for t in profiles]
    out = {"counts": sorted(counters.items()), "plans": plans, "vetoes": witness}
    if wanted:
        out["restored"] = [
            [
                g,
                len(r),
                min(r, key=lambda t: t[2] - t[1]),
                min(
                    (k for k in r if k[3] == 15),
                    key=lambda t: t[2] - t[1],
                    default=None,
                ),
            ]
            for g, r in controlled.items()
        ]
        out["transfer"] = [
            [S, omit, options[S, omit]]
            for rows in plans
            for z in rows
            if z
            for S, omit in z[-1]
        ]
    return out


def run(times, inputs):
    live = past(55, "reeval")
    env, code, witness, rows = histories()
    assert live["histories"] == rows
    target = {s: [partition(s, u) for u in code] for s in range(1, ALL)}
    reverse = {}
    for j, r in past(55, "orderbank").items():
        reverse[{"15": "quadratic", "16": "D2"}[j]] = {
            g
            for group in r["bank"].values()
            for a, b, opts, *_ in group["results"][-1][1]
            for i, g, t in opts
            if g >= 0
        }
    out = {}
    for key, cfg in schemes():
        a = evaluate(cfg, env, target, witness, reverse.get(key))
        r = live["programs"][key]
        for old, new in zip(r["plans"], a["plans"], strict=True):
            assert [v and v[:2] for v in old] == [v and v[:2] for v in new[:2]]
        out[key] = a
    return out

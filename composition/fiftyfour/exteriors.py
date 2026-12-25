"""Whole exterior tables, assembly counts, and execution costs on Jones cuts."""

from collections import Counter

import numpy as np

from .. import residuals
from ..campaign53_pilot import rewrite
from ..fiftythree.atlas import arithmetic, collected, original, program
from ._boxes import (
    ALL,
    AXES,
    OBS,
    SHAPE,
    SIZE,
    basic_names,
    codes,
    exterior,
    mismatch,
    partition,
    signatures,
    veto,
)
from ._chart import greedy, left, nodes, optimum, shape
from .livecuts import LIFTS, build
from .ordinal import cubic_gate, matrix


def schemes():
    g, roots, _ = residuals.graph()
    r = list(roots)
    yield "shared", (g, r, [])
    yield "trees", original(g, r, None)
    cu = g.ids["*", g.ids["load", "c"], g.ids["load", "u"]]
    inner = g.ids["+", g.ids["load", "x"], cu]
    sq = g.ids["*", inner, inner]
    yield "clone", original(g, r, sq)
    h, M, _ = rewrite(g)
    yield "rewrite", (h, [M[j] for j in r], [])
    yield "collected", collected(arithmetic(g, r))
    for k in LIFTS.values():
        yield k, program(*build(k))
    yield "joint", program(*cubic_gate())
    yield "joint4", program(*cubic_gate(4))
    yield "separate", program(*cubic_gate(two=True))


def network(prog, env):
    G, R, A = prog
    live = 0
    for j in R + A:
        live |= G.support[j]
    I = [i for i in range(len(G.nodes)) if live >> i & 1]
    y = G.run(env)
    assert np.array_equal(
        matrix([y[i] for i in R]), matrix(residuals.constraints(tuple(env.values())))
    )
    su = {}
    jac = {}
    users = {i: [] for i in I}
    public = 0
    cap = {}
    deriv = {}
    for i in I:
        op, *a = G.nodes[i]
        if op == "load":
            key = a[0]
            su[i] = 1 << AXES.index(key) if isinstance(key, str) and key in AXES else 0
            jac[i] = int(key == "u")
        else:
            p, q = a
            users[p].append(i)
            users[q].append(i)
            su[i] = su[p] | su[q]
            if op == "*":
                jac[i] = y[p] * jac[q] + y[q] * jac[p]
            else:
                jac[i] = jac[p] + (jac[q] if op == "+" else -jac[q])
            public += su[i] == 0
        # Magnitudes checked by integer thresholds, with sign and at least one bit.
        m = np.abs(y[i])
        assert np.max(m) < 1 << 60
        cap[i] = 2 + np.searchsorted(1 << np.arange(1, 61), m, side="right")
        d = np.abs(jac[i])
        assert np.max(d) < 1 << 60
        deriv[i] = 2 + np.searchsorted(1 << np.arange(1, 61), d, side="right")
    for j in R:
        users[j].append(None)
    aa = {j: su[j] for j in I if su[j] and G.nodes[j][0] != "load"}

    def group(h, indices):
        row = []
        for vals, K in indices:
            for i in K:
                if isinstance(vals[i], np.ndarray):
                    row.append(vals[i][h])
        return codes(np.stack(row, axis=1)) if row else np.zeros(len(h), dtype=np.int32)

    cuts = []
    for S in range(1, ALL):
        owned = [i for i in I if su[i] and not su[i] & ~S]
        links = [i for i in owned for t in users[i] if t is None or su[t] & ~S]
        pins = sorted(set(links))
        keep = sorted(set(pins) | set(A).intersection(owned))
        J = exterior(S)[:, 0]
        amount = int(np.max(sum(cap[i] for i in pins)))
        store = int(np.max(sum(cap[i] for i in keep)))
        assert all(j in users for j in pins)
        stats = [
            len(set(R) & set(owned)),
            sum(i in aa for i in owned),
            len(pins),
            len(links),
            amount,
            store,
            int(np.max(sum(cap[i] + deriv[i] for i in pins))),
        ]
        signatures = [
            group(J, [(y, pins)]),
            group(J, [(y, pins), (jac, pins)]),
            group(J, [(y, keep)]),
        ]
        cuts.append((stats, signatures))
    return {
        "graph": [[i, *G.nodes[i]] for i in I],
        "roots": R,
        "aux": A,
        "work": public + len(aa),
        "derivative_work": sum(
            3 if G.nodes[i][0] == "*" else 1 for i in I if G.nodes[i][0] != "load"
        ),
        "public": public,
        "private": len(aa),
    }, cuts


def run(times, inputs):
    env, tables, witness, count = signatures()
    assert count == [[58, 145, 2727], [879, 960, 10368], [1329, 1914, 10368]]
    # Per-region class catalog. Different labels for the same partition are merged.
    catalog = []
    index = {}

    def add(S, col):
        key = (S, col.tobytes())
        if key in index:
            return index[key]
        targets = table[S]
        row = []
        for j, k in enumerate(OBS):
            for h in range(3):
                pair = mismatch(col, targets[h][j])
                if pair:
                    record = veto(S, pair, witness[j], k, env)
                    assert len(record[2]) <= h
                    row.append([h, *record])
                    break
            else:
                row.append(None)
        index[key] = len(catalog)
        catalog.append([S, int(col.max()) + 1, row])
        return index[key]

    table = {}
    common = []
    width = [{ALL: 0} for _ in range(9)]
    for S in range(1, ALL):
        a = [[partition(S, p) for p in t] for t in tables]
        table[S] = a
        ns = [int(z.max()) + 1 for t in a for z in t]
        for j, n in enumerate(ns):
            width[j][S] = (n - 1).bit_length()
        common.append([basic_names(S), len(exterior(S)), ns, [add(S, z) for z in a[0]]])
    out = []
    fixed = left(ALL)
    balanced = shape(ALL, {s: s.bit_count() for s in range(1, ALL)})
    opt = [optimum(ALL, w) for w in width]
    for name, p in schemes():
        summary, cuts = network(p, env)
        rows = []
        total = Counter()
        for S, (stats, parts) in enumerate(cuts, 1):
            ids = [add(S, z) for z in parts]
            for z, i in enumerate(ids):
                for j, v in enumerate(catalog[i][2]):
                    assert v is None or v[0] > 0
                    total[z, j, 3 if v is None else v[0]] += 1
            rows.append([*stats, *ids])
        grant = [
            {s: row[i] for s, row in enumerate(rows, 1)} | {ALL: 0} for i in range(7)
        ]
        gate = shape(ALL, grant[1])
        narrow = greedy(ALL, grant[2])
        peak = optimum(ALL, grant[4])
        picks = []
        for T in (fixed, balanced, gate, narrow, peak[2], opt[6][2]):
            terms = nodes(T)[:-1]
            picks.append([T, [max(w[x] for x in terms) for w in grant + width]])
        out.append(
            [
                name,
                summary,
                rows,
                sorted([*t, k] for t, k in total.items()),
                list(peak),
                picks,
            ]
        )
    return {
        "axes": AXES,
        "shape": SHAPE,
        "size": SIZE,
        "observers": OBS,
        "class_counts": count,
        "first_refinements": [[list(w) for w, _ in seq] for seq in witness],
        "common_cuts": common,
        "profiles": catalog,
        "optimum": opt,
        "costs": [
            "roots",
            "computed",
            "boundary",
            "ports",
            "live_bits",
            "with_aux_bits",
            "with_derivative_bits",
        ],
        "profiles_per_cut": ["boundary", "boundary_and_partial_u", "boundary_and_aux"],
        "order": [
            "printed",
            "balanced",
            "gate_balanced",
            "narrow",
            "minimum_bits",
            "minimum_mask_two",
        ],
        "programs": out,
    }

"""Learn on XIII's misses and audit on disjoint observation bases."""

import json
from collections import Counter
from time import perf_counter

from ..campaign13 import ARCHIVE
from ..geometry import basis, indices
from ..thirteen import rdic as prev
from ..twelve import union as u

HOLD = (29, 31, 33, 34, 35, 37, 38, 39, 40, 41, 42, 45)


def explains(cert, available, span):
    return all(tuple(k) in available for k in cert["rows"]) and prev.outside(
        span, cert["functional"]
    )


def fit(panel, loops, times):
    axes = (*u.BASES, panel["extra"])
    level = panel["level"]
    obs = {b: u.observe(loops, b) for b in (*axes, *prev.EXTRA, *HOLD)}
    masks = sorted({m for m, *_ in panel["cases"]})
    known = panel["library"]
    added = []
    cache = {}

    def query(m, drop, b):
        src = [axes[j] for j in indices(m)] + ([b] if b else [])
        rows = {(k, j): r for k in src for j, r in enumerate(obs[k]) if [k, j] != drop}
        span = []
        for k in src:
            key = k, drop[1] if drop and drop[0] == k else None
            if key not in cache:
                cache[key] = u.flags(
                    u.reduce_flags([r for j, r in enumerate(obs[k]) if [k, j] != drop], depth=level)
                )[-1]
            span += cache[key]
        return rows, basis(span)

    t = perf_counter()
    for m, drop, b, gap, hit in panel["cases"]:
        if hit or not gap:
            continue
        rows, span = query(m, drop, b)
        if any(explains(c, rows, span) for c in added):
            continue
        cert = prev.small(rows, len(loops), level, span)
        if not explains(cert, rows, span):
            raise ArithmeticError("fit")
        added.append(cert)
    times["learn"] = perf_counter() - t

    # Match marked integer rows wherever the exact same observation
    # occurs. Keep the signs and multiplicity of the learned identity.
    def values(c):
        return [obs[k][j] for k, j in c["rows"]]

    pool = known + added
    evidence = [values(c) for c in pool]

    def decide(rows, span):
        ids = {v for v in rows.values()}
        direct = next((i for i, c in enumerate(pool) if explains(c, rows, span)), None)
        transfer = next(
            (
                i
                for i, (c, ev) in enumerate(zip(pool, evidence))
                if all(v in ids for v in ev) and prev.outside(span, c["functional"])
            ),
            None,
        )
        return direct, transfer

    training = Counter()
    for m, drop, b, gap, hit in panel["cases"]:
        a, t = decide(*query(m, drop, b))
        if (
            (a is not None) != bool(gap)
            or (t is not None) != bool(gap)
            or (a is not None and a < len(known)) != hit
        ):
            raise ArithmeticError("training")
        training[a] += 1
    tests = []
    marked = sorted({tuple(row) for c in known for row in c["rows"]})
    for m in masks:
        # A new chart alone and each single marked-row deletion
        # on that same extension. No test observation enters fitting.
        drops = [None] + [list(v) for v in marked if m >> axes.index(v[0]) & 1]
        for b in HOLD:
            for drop in drops:
                rows, span = query(m, drop, b)
                tests.append((m, b, drop, rows, span))
    t = perf_counter()
    answers = [decide(rows, span) for m, b, d, rows, span in tests]
    times["library"] = perf_counter() - t
    t = perf_counter()
    cases = []
    for (m, b, drop, rows, span), (a, q) in zip(tests, answers):
        joint = u.flags(u.reduce_flags(list(rows.values()), depth=level))[-1]
        gap = len(joint) - len(span)
        if (a is not None and q is None) or (q is not None and gap <= 0):
            raise ArithmeticError("false positive")
        cases.append([m, b, drop, gap, a, q])
    times["truth"] = perf_counter() - t
    return dict(
        centre=panel["centre"],
        level=level,
        base=panel["extra"],
        initial=len(known),
        trained=added,
        train_hits=sorted([(-1 if k is None else k, v) for k, v in training.items()]),
        cases=cases,
    )


def run(times, inputs):
    panel = json.loads((ARCHIVE / "rdic.json").read_text())
    if set(HOLD) & set((*u.BASES, *prev.EXTRA, *u.EXTRA)):
        raise ArithmeticError("split")
    charts = {c["centre"]: c["loops"] for c in u.charts()}
    return [
        fit(r, charts[r["centre"]], times.setdefault(str((r["centre"], r["level"])), {}))
        for r in panel
    ]


def restricted(gaps):
    coeff = u.coefficients(gaps)
    exact = u.zeta(coeff)
    # First factor every labelled unit toggle, then evaluate the remaining
    # sparse signed table, including terms that cancel at the full set.
    neutral = sum(
        1 << j for j in range(7) if all(gaps[i] == gaps[i ^ (1 << j)] for i in range(128))
    )
    active = [(k, v) for k, v in enumerate(coeff) if v and not k & neutral]
    rebuilt = [0 if m & neutral else sum(v for k, v in active if m & k == k) for m in range(128)]
    if exact != rebuilt:
        raise ArithmeticError("restricted query")
    groups = {}
    for m, x in enumerate(exact):
        groups.setdefault(m.bit_count(), set()).add(x)
    return dict(
        neutral=neutral,
        terms=active,
        full=exact[-1],
        nonzero=sum(bool(x) for x in exact),
        alphabet=max(map(len, groups.values())),
        witness=next(([m, x] for m, x in enumerate(exact) if x), None),
    )


def union(times, inputs):
    out = []
    for c in u.charts():
        loops = c["loops"]
        t = perf_counter()
        obs = {b: u.observe(loops, b) for b in (*u.BASES, *HOLD)}
        first = [
            u.reduce_flags([r for j in indices(m) for r in obs[u.BASES[j]]]) for m in range(64)
        ]
        for b in HOLD:
            table = [u.flags(v) for v in first] + [
                u.flags(u.reduce_flags(obs[b], v)) for v in first
            ]
            for k, level in enumerate(zip(*table), 1):
                if k == 1:
                    continue
                q = u.detail([level[1 << i] for i in range(7)], level, len(loops))
                gaps = [a - d for a, d in zip(q["intersections"], q["common"])]
                v = restricted(gaps)
                if v["full"] != q["overcount"][-1]:
                    raise ArithmeticError("sign")
                out.append(dict(centre=c["centre"], extra=b, k=k, **v))
        times[c["centre"]] = perf_counter() - t
    return out

"""Reorder signed programs without changing their full coefficient tables."""

from collections import Counter, defaultdict
from ..twentythree.compiler import live, verify, library
from ..twentyfour.compiler import (
    blocks,
    partial,
    compile_pair,
    features,
    p,
    price,
)
from .common import get


def reorder(plan, reverse):
    new = []
    mapping = {i: i for i in range(19)}

    def emit(v):
        j = abs(v)
        if j not in mapping:
            op, a, b = plan["ops"][j - 19]
            if reverse:
                y = emit(b)
                x = emit(a)
            else:
                x = emit(a)
                y = emit(b)
            new.append([op, x, y])
            mapping[j] = 18 + len(new)
        return mapping[j] if v >= 0 else -mapping[j]

    outs = plan["outputs"]
    for t in outs[::-1] if reverse else outs:
        emit(t)
    h = dict(plan, ops=new, outputs=list(map(emit, outs)))
    assert len(new) == len(plan["ops"])
    h["peak"] = live(h)
    return h


def schedule(plan):
    choices = [plan, reorder(plan, False), reorder(plan, True)]
    result = min(choices, key=lambda a: a["peak"])
    verify(result)
    return result, [t["peak"] for t in choices]


def run(times, inputs):
    panel = get("compiler")
    lib = list(blocks())
    records = []
    examples = {}
    costs = defaultdict(list)
    peaks = Counter()
    for rec in panel["records"]:
        m, i, j, k, h, a, n, r, lower, u = rec
        over = lib[i][0] & lib[j][0]
        x = partial(i, lib[i][1], (m ^ over) | k)
        y = partial(j, lib[j][1], m ^ k)
        plan, z = compile_pair(x, y, m)
        assert [
            len(x.keys() & y.keys()),
            len(features(x) & features(y)),
            len(z),
            plan["adds"],
            plan["lower"],
            plan["peak"],
        ] == rec[4:]
        best, bounds = schedule(plan)
        t = best["peak"]
        peaks[u, t] += 1
        if u > 32 or t > 32:
            examples.setdefault(str((u, t)), [rec, best])
        if t <= 32:
            for rate in (1, 32):
                costs[m, rate].append((rate * n + r, t, len(records)))
        records.append([*rec, *bounds[1:]])
    ties = []
    for key, v in costs.items():
        bill, peak, pos = min(v)
        ties.append(
            [
                *key,
                bill,
                peak,
                pos,
                sum(r[0] == bill for r in v),
                sum(r[:2] == (bill, peak) for r in v),
            ]
        )
    # Keep physical names through every host attachment.
    hosts, _ = library()
    hold = []
    old = get("steering")
    for h, m, idx, axis, opts in old["data"]:
        core = p.targets(hosts[h], 1 << idx, [], [])[0]
        scored = []
        for (i, j, k), control in zip(old["menu"][str(m)], opts, strict=True):
            over = lib[i][0] & lib[j][0]
            x, y = partial(i, lib[i][1], (m ^ over) | k), partial(j, lib[j][1], m ^ k)
            _, z = compile_pair(x, y, m)
            t, _ = compile_pair(core, z, m | 1 << idx)
            w, bounds = schedule(t)
            assert [
                price(t),
                len(x.keys() & y.keys()) + len(z.keys() & core.keys()),
                len(features(x) & features(y)) + len(features(z) & features(core)),
            ] == control
            scored.append([*control, t["products"], t["adds"], t["lower"], *bounds])
        hold.append([h, m, idx, axis, scored])
    return dict(
        records=records,
        peaks=sorted(peaks.items()),
        examples=examples,
        ties=ties,
        hosts=hold,
    )

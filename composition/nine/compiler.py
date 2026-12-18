"""Select forest assemblies jointly with signed corrections across components."""

import json
from collections import Counter
from functools import lru_cache
from itertools import combinations
from time import perf_counter

from ..campaign8 import ARCHIVE
from ..eight import corrections as c
from ..seven import forest as f


def candidates(forms, cap=32):
    # Retain up to three locally best trees per nonnegative component,
    # including zero-gain components which can support later joins.
    choices = {}
    for mask in range(1, 512):
        k = mask.bit_count()
        if not 2 <= k <= 5:
            continue
        pos = tuple(f.indices(mask))
        rows = [tuple(r[j] for j in pos) for r in forms]
        raw = sum(sum(map(abs, r)) for r in rows) - k + 1
        signed = [
            [tuple(f.sign(i, z) * x for i, x in enumerate(r)) for r in rows]
            for z in range(1 << (k - 1))
        ]
        best = -1
        for tree in f.trees((1 << k) - 1):
            table = f.prices(tree, k)
            for z, rs in enumerate(signed):
                score = raw - sum(table[r] for r in rs)
                if score < 0 or score < best:
                    continue
                if score > best:
                    best = score
                    choices[mask] = []
                if len(choices[mask]) < 3:
                    choices[mask].append((score, (pos, tree, z)))

    @lru_cache(None)
    def solve(mask):
        if not mask:
            return [(0, ())]
        bit = mask & -mask
        pool = list(solve(mask ^ bit))
        for m, blocks in choices.items():
            if m & bit and m & ~mask == 0:
                pool.extend((v + u, (b,) + rest) for v, b in blocks for u, rest in solve(mask ^ m))
        pool.sort(key=lambda x: -x[0])
        return pool[:cap]

    return solve(511)


def second(stage, first, rows, axis):
    # Freeze all purchases from the winning first matching. Regroup
    # their consumers, retaining their signs and the old input letters.
    start = 9 + len(stage["sums"])
    index = {j: j for j in range(1, start + 1)}
    gates = first["gates"][: start - 9]
    for pair, j, _, _ in first["corrections"]:
        gates.append(pair)
        index[j] = 9 + len(gates)

    def leaves(x):
        if x < 0:
            return tuple(-v for v in leaves(-x))
        if x in index:
            return (index[x],)
        return tuple(v for a in first["gates"][x - 10] for v in leaves(a))

    requests = {abs(j): leaves(abs(j)) for j in first["outputs"]}
    counts = Counter()
    for refs in requests.values():
        counts.update(
            {c.canon(a, b) for a, b in combinations(refs, 2) if max(abs(a), abs(b)) > start}
        )
    keys = sorted(k for k, n in counts.items() if n > 1)
    gain, plan = c.allocate(keys, requests)
    used = {}
    outputs = {}
    for j, (pairs, left) in plan.items():
        terms = list(left)
        for a, b in pairs:
            k = c.canon(a, b)
            if k not in used:
                gates.append(k)
                used[k] = len(gates) + 9
            terms.append(used[k] if k in ((a, b), (b, a)) else -used[k])
        x, *tail = terms
        for y in tail:
            gates.append((x, y))
            x = 9 + len(gates)
        outputs[j] = x
    out = tuple(outputs[abs(i)] * (1 if i > 0 else -1) for i in first["outputs"])
    prog = c.Circuit(0, tuple(gates), out)
    adj = prog.transpose(9)
    c.trace(prog, rows)
    c.trace(adj, tuple(zip(*rows)))
    after = len(adj.gates if axis == 2 else gates)
    if first["after"] - after != gain:
        raise ArithmeticError("second layer")
    return dict(after=after, gates=gates, outputs=out, options=keys, shared=list(used))


def compare(rows, axis, base, ref):
    first = c.optimize(base, rows, axis)
    if first["after"] != ref["after"]:
        raise ArithmeticError("VIII")
    fixed = second(base, first, rows, axis)
    pool = candidates(sorted(set(map(f.orient, rows))))
    trials = [(base, first, fixed)]
    skipped = 0
    for gain, forest in pool:
        if gain < base["gain"] - 2:
            continue
        if gain > base["gain"]:
            raise ArithmeticError("base")
        if json.dumps(forest) == json.dumps(base["forest"]):
            continue
        try:
            stage = f.assemble(rows, axis, gain, forest)
        except ValueError as exc:
            if str(exc) != "unused input or gate":
                raise
            skipped += 1
            continue
        fst = c.optimize(stage, rows, axis)
        trials.append((stage, fst, second(stage, fst, rows, axis)))
    one = min(trials, key=lambda r: r[1]["after"])
    two = min(trials, key=lambda r: r[2]["after"])
    return dict(
        fixed=fixed,
        one=one[1],
        two=two[2],
        forest_one=one[0]["forest"],
        forest_two=two[0]["forest"],
        trials=[
            (a["after"], b["after"], d["after"], len(b["options"]), len(d["options"]))
            for a, b, d in trials
        ],
        dead=skipped,
    )


def run(times, inputs):
    # Rebuild the original plan for each host to preserve the VII tie break.
    old = json.loads((ARCHIVE / "compiler.json").read_text())
    out = {}
    for name, h in c.variants():
        start = perf_counter()
        stages = []
        for axis, rows in enumerate(zip(*h)):
            base = f.nested(rows, axis)
            stages.append(compare(rows, axis, base, old[name]["stages"][axis]))
        costs = {key: f.verify([s[key] for s in stages]) for key in ("fixed", "one", "two")}
        out[name] = dict(previous=old[name]["after"], dag=old[name]["dag"], **costs, stages=stages)
        times[name] = perf_counter() - start
    return out

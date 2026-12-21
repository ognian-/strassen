"""Two extra merges, with signed parent changes and exact occurrence schedules."""

import json
from collections import Counter
from functools import cache
from itertools import combinations
from time import perf_counter

from ..twentyseven import stock as prior
from .common import get

rule = cache(prior.rule)
negative = cache(prior.negative)
column = prior.prior.column


@cache
def joins(a, b):
    if column(a) == column(b):
        return ()
    return tuple(
        (tuple(sorted((a, b))), (prior.signed(t),))
        for t in prior.prior.prior.join(a, b)
    )


def inventory(s, ops):
    supply = Counter(s.live) + Counter(y for a, b in ops for y in b)
    need = Counter([s.G, s.Z]) + Counter(x for a, b in ops for x in a)
    return supply, need


def schedules(s, splits, joins0, cap=31):
    actions = (*splits, *joins0, s.fwd, s.back, s.target)
    assert len({rule(h) for h in actions}) == len(actions) - 1
    keys = sorted(s.live | {v for op in actions for side in op for v in side})
    idx = {v: 1 << i for i, v in enumerate(keys)}

    def mask(side):
        return sum(idx[x] for x in side)

    closed = {v: mask(x for x in keys if column(x) == column(v)) for v in keys}
    ops = []
    for a, b in actions:
        if s.sealed.intersection(a) or s.G in a or len(set(map(column, b))) != len(b):
            return {}, 0
        ops.append((mask(a), mask(b), sum(closed[x] for x in b)))
    goal = mask([s.G, s.Z])
    outputs = [mask(t[1]) for t in joins0]

    @cache
    def visit(done, live, used):
        if done == (1 << len(actions)) - 1:
            return {used: (1, ())} if live & goal == goal else {}
        out = {}
        for i, (before, after, space) in enumerate(ops):
            if done >> i & 1 or before & live != before:
                continue
            left = live ^ before
            if left & space:
                continue
            nxt = left | after
            if nxt.bit_count() > cap:
                continue
            f = used
            for j, h in enumerate(outputs):
                if done >> (len(splits) + j) & 1 and h & before:
                    f |= 1 << j
            for key, (n, example) in visit(done | 1 << i, nxt, f).items():
                if key in out:
                    m, q = out[key]
                    out[key] = (n + m, q)
                else:
                    out[key] = (n, (i, *example))
        return out

    result = visit(0, mask(s.live), 0)
    return {
        f: (n, tuple(actions[i] for i in code)) for f, (n, code) in result.items()
    }, visit.cache_info().currsize


def augment(s, splits, earlier):
    base = (*splits, *earlier, s.fwd, s.back, s.target)
    available = (s.live | {h for u, v in base for h in v}) - s.sealed - {s.G}
    for i, op in enumerate(splits):
        (u,) = op[0]
        other = splits[:i] + splits[i + 1 :]
        for h in sorted(available - {u}):
            for m in joins(u, h):
                (w,) = m[1]
                for keep in op[1]:
                    for diff in joins(w, negative(keep)):
                        (r,) = diff[1]
                        step = (w,), tuple(sorted((keep, r)))
                        yield tuple(sorted((*other, step))), (*earlier, m)


@cache
def parity(v):
    a, b, c = v
    return sum(
        1 << (81 * i + 9 * j + k)
        for i, x in enumerate(a)
        for j, y in enumerate(b)
        for k, z in enumerate(c)
        if x * y * z
    )


def residual(s, ops):
    supply, need = inventory(s, ops)
    if not need - supply:
        return "ready"
    # Relax a final repair to arbitrary integer combinations of free terms.
    basis = {}

    def reduce(z):
        while z:
            p = z.bit_length() - 1
            if p not in basis:
                return z
            z ^= basis[p]
        return 0

    for v in supply - need:
        if v in s.sealed or v == s.G:
            continue
        x = reduce(parity(v))
        if x:
            basis[x.bit_length() - 1] = x
    if any(reduce(parity(v)) for v in need - supply):
        return "outside"
    return "span"


def search(s):
    counts = Counter()

    def observe(actions):
        seen = set()
        for seq in actions:
            if seq not in seen:
                seen.add(seq)
                yield seq

    done = set()
    wins = Counter()
    records = {}
    (A,) = [v for v in s.target[1] if v != s.G]
    F = s.fwd, s.back, s.target
    audit = Counter()

    def candidate(tag, steps, joins0):
        counts[tag + "/generated"] += 1
        ops = (*steps, *joins0, *F)
        if len(set(map(rule, ops))) != len(ops) - 1:
            return
        counts[tag + "/unique_rules"] += 1
        supply, need = inventory(s, ops)
        if need - supply:
            return
        counts[tag + "/inventory"] += 1
        key = steps, tuple(sorted(joins0))
        if key in done:
            return
        done.add(key)
        counts[tag + "/distinct"] += 1
        cap = 31 if len(steps) == 7 else 30
        answers, n = schedules(s, *key, cap)
        counts[tag + "/states"] += n
        for f, (r, path) in sorted(answers.items()):
            k = tag + "/" + str(f.bit_count())
            wins[k] += r
            if k not in records:
                proof = s.hydrate(path)
                assert max(proof["heights"]) <= cap
                records[k] = [proof, joins0]

    initial = set()
    for tag, seq in prior.families(s, A):
        steps = tuple(sorted(map(prior.split, seq)))
        if steps in initial:
            continue
        initial.add(steps)
        base = (*steps, *F)
        dup = len(base) - 1 - len(set(map(rule, base)))
        counts["input" + str(dup)] += 1
        if dup > 2:
            continue
        if dup == 0:
            allowed = (s.live | {h for u, v in base for h in v}) - s.sealed - {s.G}
            for u, v in combinations(sorted(allowed), 2):
                for first in joins(u, v):
                    if rule(first) in set(map(rule, base)):
                        continue
                    for x, y in combinations(sorted(allowed | set(first[1])), 2):
                        for second in joins(x, y):
                            candidate("literal", steps, (first, second))
        for x, m in observe(augment(s, steps, ())):
            base = (*x, *m, *F)
            if len(set(map(rule, base))) < len(base) - 2:
                continue
            supply, need = inventory(s, base)
            if sum((need - supply).values()) > 2:
                continue
            counts["first"] += 1
            for y, q in augment(s, x, m):
                candidate("two", y, q)
                for t in range(7):
                    p = y[:t] + y[t + 1 :]
                    if len(set(map(rule, (*p, *q, *F)))) == 10:
                        audit[residual(s, (*p, *q, *F))] += 1
                    candidate("six", p, q)
    return {"counts": counts, "wins": wins, "examples": records, "drop": audit}


def run(times, inputs):
    start = perf_counter()
    old = prior.old
    binding, interfaces, t, nodes, initial, _, _, interface = old.prior.setup()
    assert old.prior.selector(binding, interfaces, t, nodes)
    times["setup"] = perf_counter() - start
    start = perf_counter()
    s = prior.prior.Search(nodes, initial, interface)
    previous = get("stock")
    assert json.loads(json.dumps(prior.examine(s))) == previous["result"]
    baseline = s.scan()
    assert json.loads(json.dumps(baseline["success"])) == previous["schedules"]
    assert max(max(x["heights"]) for x in baseline["samples"]["Q"]) == 32
    times["controls"] = perf_counter() - start
    start = perf_counter()
    results = search(s)
    times["search"] = perf_counter() - start
    from plan17_records import term_sum
    from plan29_input import hydrate_bridge_node

    start = perf_counter()
    logs = []
    for tag, (proof, extra) in results["examples"].items():
        ops = [hydrate_bridge_node(v) for v in proof["steps"]]
        assert old.prior.selector(binding, interfaces, t, ops)
        assert old.replay(ops, initial, interface) == (
            proof["heights"],
            proof["guards"],
        )
        live = initial.copy()
        merges = []
        for i, op in enumerate(ops):
            live.subtract(op.required_terms)
            live.update(op.produced_terms)
            assert term_sum(live.elements()) == term_sum(initial.elements())
            if prior.prior.fixed(op) in extra:
                used = [
                    j
                    for j, (parents, h) in enumerate(proof["uses"])
                    if any(v == i for v, k in parents)
                ]
                assert len(used) <= 1
                merges.append([i, used[0] if used else None])
        assert {s.G, s.Z} <= {prior.signed(x.factors) for x in live.elements()}
        assert len(merges) == 2 and sum(j is not None for i, j in merges) == int(
            tag[-1]
        )
        logs.append([tag, merges])
    times["replay"] = perf_counter() - start
    return {
        "result": results,
        "control": previous["schedules"],
        "one": previous["result"]["counts"],
        "logs": logs,
    }

"""Consumed merges in the signed single-factor service grammar."""

import json
from collections import Counter
from functools import cache
from itertools import product
from time import perf_counter

from ..twentysix import stock as prior
from .common import get

old = prior.old
signed = prior.signed
negative = prior.negative
rule = prior.rule
split = prior.split


def single(inputs, v, n):
    for s in inputs:
        for t in old.orient(v):
            if old.distance(s, t) == n:
                yield from old.step_paths(s, t)


def exact_paths(x, y, n):
    if old.distance(x, y) > n:
        return
    if n == 0:
        yield ()
        return
    for i in range(3):
        for v in old.graph()[1][x[i]]:
            child = old.replace(x, i, v)
            if old.distance(child, y) >= n:
                continue
            other = old.replace(x, i, old.sub(x[i], v))
            for tail in exact_paths(child, y, n - 1):
                yield ((x, child, other),) + tail


def extra_fork(s, v, w):
    # At three steps include nonshortest continuations to either daughter.
    for a, b in product(old.orient(v), old.orient(w)):
        for pre in range(3):
            for left in range(3 - pre):
                right = 2 - pre - left

                def grow(x, n):
                    if (
                        old.distance(x, a) > n + left + 1
                        or old.distance(x, b) > n + right + 1
                    ):
                        return
                    for h in range(3):
                        for u in old.graph()[1][x[h]]:
                            y = old.replace(x, h, u)
                            z = old.replace(x, h, old.sub(x[h], u))
                            if n:
                                for tail in grow(y, n - 1):
                                    yield ((x, y, z),) + tail
                            elif old.distance(z, b) <= right:
                                for p, q in product(
                                    exact_paths(y, a, left), exact_paths(z, b, right)
                                ):
                                    yield ((x, y, z),) + p + q

                yield from grow(s, pre)


def forks(inputs, v, w, n):
    # Isolate all equal-cost branches, not just the first one.
    V, E, d, F = old.graph()

    @cache
    def options(x, y, z, axis):
        pool = F if axis else ((t, t, t) for t in V)
        g = old.branch(x, y, z, axis)[0]
        return [(u, a, b) for u, a, b in pool if d[x][u] + d[y][a] + d[z][b] == g]

    for s in inputs:
        for a, b, h in product(old.orient(v), old.orient(w), range(3)):
            if 1 + sum(old.branch(s[j], a[j], b[j], j == h)[0] for j in range(3)) != n:
                continue
            for blocks in product(
                *(options(s[j], a[j], b[j], j == h) for j in range(3))
            ):
                p, q, r = zip(*blocks)
                for top, left, right in product(
                    old.step_paths(s, p), old.step_paths(q, a), old.step_paths(r, b)
                ):
                    yield top + ((p, q, r),) + left + right


def families(s, A):
    S = s.sources
    for q, g in prior.prior.forests(S, s.Y, s.Q, s.Z, s.P):
        yield "YZQ" if q else "YZP", g
    for tag, p0, p1 in (
        ("YQ-AZ", forks(S, s.Y, s.Q, 5), single([A], s.Z, 2)),
        ("YZ-AP", forks(S, s.Y, s.Z, 5), single([A], s.P, 2)),
        ("P-AYZ", single(S, s.P, 4), extra_fork(A, s.Y, s.Z)),
        ("Y-APZ", single(S, s.Y, 4), forks([A], s.P, s.Z, 3)),
    ):
        for u, v in product(p0, p1):
            yield tag, u + v


def check_orders(s, splits, merge):
    base = (*splits, merge, s.fwd, s.back, s.target)
    assert len({rule(h) for h in base}) == len(base) - 1 == 9
    # Count all words with literal copies, including the first consumer.
    keys = sorted(s.live | {v for op in base for side in op for v in side})
    idx = {v: 1 << i for i, v in enumerate(keys)}

    def mask(S):
        return sum(idx[x] for x in S)

    closed = {
        v: mask(x for x in keys if prior.column(x) == prior.column(v)) for v in keys
    }
    steps = []
    for a, b in base:
        if s.sealed.intersection(a) or len({prior.column(x) for x in b}) != len(b):
            return [], 0
        steps.append((mask(a), mask(b), sum(closed[x] for x in b)))
    goal = mask([s.G, s.Z])
    mark = idx[merge[1][0]]

    @cache
    def walk(p, live_mask, stage):
        if p == (1 << len(base)) - 1:
            if goal & live_mask != goal:
                return {}
            if stage == -1 and mark != idx[s.Z]:
                return {}
            return {stage: (1, ())}
        answer = {}
        for i, (before, after, space) in enumerate(steps):
            if p >> i & 1 or before & live_mask != before:
                continue
            left = live_mask ^ before
            if space & left:
                continue
            new = left | after
            if new.bit_count() > 31:
                continue
            tag = stage
            if i == len(splits):
                tag = -1
            elif stage == -1 and before & mark:
                tag = i
            for end, (num, path) in walk(p | 1 << i, new, tag).items():
                if end in answer:
                    q, r = answer[end]
                    answer[end] = (q + num, r)
                else:
                    answer[end] = (num, (i, *path))
        return answer

    choices = walk(0, mask(s.live), -2)
    result = []
    for i, (count, path) in sorted(choices.items()):
        plan = [base[k] for k in path]
        cert = s.hydrate(plan)
        assert max(cert["heights"]) <= 31
        result.append([i, count, cert])
    return result, walk.cache_info().currsize


def examine(s):
    (A,) = [v for v in s.target[1] if v != s.G]
    F = [s.fwd, s.back, s.target]
    assert [
        min(old.distance(A, t) for t in old.orient(v)) for v in (s.P, s.Y, s.Q, s.Z)
    ] == [
        2,
        1,
        3,
        2,
    ]
    assert all(not list(prior.prior.join(s.Z, v)) for v in (s.P, s.Y, s.Q))
    costs = [old.sharing(A, s.Z, v)[0] for v in (s.P, s.Y, s.Q)]
    assert costs == [3, 2, 4]
    forbidden = list(forks([A], s.Y, s.Z, 2))
    assert forbidden and all(rule(split(g[0])) == rule(s.target) for g in forbidden)
    counts = {k: Counter() for k in ("YZQ", "YZP", "YQ-AZ", "YZ-AP", "P-AYZ", "Y-APZ")}
    witnesses = []
    seen = set()
    pairs = set()
    sample = {}
    for tag, seq in families(s, A):
        c = counts[tag]
        c["paths"] += 1
        splits = tuple(sorted(map(split, seq)))
        assert len(splits) == 7
        if splits in seen:
            continue
        seen.add(splits)
        c["unique"] += 1
        ops = (*splits, *F)
        if len({rule(t) for t in ops}) != 9:
            continue
        c["distinct"] += 1
        for k, op in enumerate(splits):
            (u,) = op[0]
            left = tuple(v for j, v in enumerate(splits) if j != k)
            rest = (*left, *F)
            produced = Counter(v for t in rest for v in t[1])
            required = Counter(v for t in rest for v in t[0])
            for v, r in (op[1], op[1][::-1]):
                c["oriented"] += 1
                h = negative(r)
                if h in s.sealed or h == s.G:
                    continue
                if h not in produced and h not in s.live:
                    continue
                c["offered"] += 1
                # Distinct signed occurrences cannot be drawn twice.
                merge = (tuple(sorted((u, h))), (v,))
                assert rule(merge) == rule(op)
                need = required + Counter(merge[0]) + Counter([s.Z, s.G])
                supply = produced + Counter(merge[1]) + Counter(s.live)
                if need - supply:
                    trials, states = check_orders(s, left, merge)
                    assert not trials
                    sample.setdefault(tag, []).append(
                        dict(
                            splits=left,
                            special=F,
                            reverse=op,
                            merge=merge,
                            live=sorted(s.live),
                            goals=[s.Z, s.G],
                            absent=sorted((need - supply).items()),
                            states=states,
                        )
                    )
                    continue
                c["inventory"] += 1
                if (left, merge) in pairs:
                    continue
                pairs.add((left, merge))
                c["families"] += 1
                trials, states = check_orders(s, left, merge)
                c["states"] += states
                if trials:
                    c["success"] += 1
                    witnesses.extend((tag, *t) for t in trials)
                else:
                    sample.setdefault(tag, [left, merge])
    return dict(
        costs=costs, bounds=s.lower(), counts=counts, winners=witnesses, rejected=sample
    )


def run(times, inputs):
    t0 = perf_counter()
    binding, interfaces, t, nodes, initial, _, _, interface = old.prior.setup()
    assert old.prior.selector(binding, interfaces, t, nodes)
    times["setup"] = perf_counter() - t0
    t0 = perf_counter()
    before = get("stock")
    s = prior.Search(nodes, initial, interface)
    ctrl = s.scan()
    assert json.loads(json.dumps(ctrl)) == before["result"]
    assert s.lower() == before["pairs"]
    assert before["original"] == old.retained_pair(
        [x for x in initial if x.factors in s.sources],
        nodes[0],
        nodes[1],
        interface["r2_witness"],
    )
    times["controls"] = perf_counter() - t0
    t0 = perf_counter()
    result = examine(s)
    from plan29_input import hydrate_bridge_node

    for tag, i, n, sample in result["winners"]:
        ops = tuple(map(hydrate_bridge_node, sample["steps"]))
        assert old.prior.selector(binding, interfaces, t, ops)
        assert old.replay(ops, initial, interface) == (
            sample["heights"],
            sample["guards"],
        )
    times["paths"] = perf_counter() - t0
    return dict(
        result=result,
        prior=before["original"],
        control=ctrl["counts"],
        schedules=ctrl["success"],
    )

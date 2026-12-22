"""Physical release, dead corners and reversible schedule edits."""

from itertools import combinations
from functools import cache
from ..thirtytwo.walsh import w
from ..thirtythree.links import assess
from .common import past


def run(times, inputs, inspect=None):
    result = []
    examples = list(w.examples())
    for item, arch in zip(past(33, "links")["walsh"], past(32, "walsh")):
        r = examples[item["id"]]
        ops = r["ops"][:2] + item["sample"][2] + r["ops"][8:]
        p = w.x.Program(16)
        p.ops = ops
        p.outputs = r["outputs"]
        p.check()
        _charges = [
            w.charge.old.prev.program(dict(r, ops=ops, ledger=p.ledger()), k, False)
            for k in (0, 8)
        ]
        full = {i: {abs(x) for x in t[:2] if x} for i, t in enumerate(ops, 17)}
        ends = set(map(abs, p.outputs))

        def local(free):
            keys = set(range(17, 25)) | set(free)
            need = (
                ends | set().union(*(v for i, v in full.items() if i not in keys))
            ) & (keys | set(range(1, 17)))
            return {i: ops[i - 17][:2] for i in sorted(keys)}, need

        def loads(path):
            live = set(ends)
            a = []
            for j in path[::-1]:
                a.append(len(live))
                live.remove(j)
                live.update(full[j])
            assert live == set(range(1, 17))
            return a[::-1]

        free = item["free"]
        choices = []
        for j in sorted(set(arch["suffix"]) - set(free)):
            if not full[j] <= set(range(1, 25)) | set(free):
                continue
            add = free + [j]
            small, need = local(add)
            # Erasing an early packet reintroduces its last external inputs.
            failures = []
            for size in (1, 2, 3):
                for g in combinations(add, size):
                    keep = set().union(*(full[k] for k in set(add) - set(g))) | need
                    missing = set().union(*(full[k] for k in g)) - keep
                    if len(missing) > len(g):
                        failures.append([g, sorted(missing)])
            choices.append([j, failures])
        third = next((j for j, q in choices if q), choices[0][0])
        small, need = local(free + [third])
        prefix = assess(small, sum(1 << j for j in need), 21, {}, range(22, 25))
        suffix = [j for j in arch["suffix"] if j not in small]
        trace = loads(list(prefix["order"]) + suffix)
        assert max(trace) <= 21
        # A release contains every old schedule with the old suffix.
        small, need = local(free)
        corner = item["tests"][1]["defect"]
        at = frozenset(corner[0] + [v.bit_length() - 1 for v in corner[1]])

        @cache
        def live(s):
            return (need | set().union(*(full[j] for j in small.keys() - s))) - (
                small.keys() - s
            )

        @cache
        def complete(s, discard=0, cap=21):
            if len(live(s) - {discard}) > cap:
                return None
            if len(s) == len(small):
                return ()
            for j in sorted(small.keys() - s):
                if full[j] & (small.keys() - s):
                    continue
                q = complete(s | {j}, discard, cap)
                if q is not None:
                    return (j, *q)

        assert complete(at) is None
        _relief = [
            [v, q] for v in sorted(live(at)) if (q := complete(at, v)) is not None
        ]
        _first = [
            [j, sorted(live(at | {j}))]
            for j in sorted(small.keys() - at)
            if not full[j] & (small.keys() - at)
        ]
        path = list(complete(frozenset()))

        def spill(start):
            @cache
            def walk(s, away):
                if len(live(s)) > 21 + bool(away):
                    return
                if len(s) == len(small):
                    return () if not away else (-away,)
                for j in sorted(small.keys() - s):
                    if full[j] & (small.keys() - s) or away in full[j]:
                        continue
                    nxt = s | {j}
                    if away and len(live(nxt)) <= 21:
                        z = complete(nxt)
                        if z is not None:
                            return (j, -away, *z)
                    z = walk(nxt, away)
                    if z is not None:
                        return (j, *z)

            return [
                [v, z] for v in sorted(live(start)) if (z := walk(start, v)) is not None
            ]

        paid = [[sorted(s), spill(s)] for s in (at, at | {23})]
        for state, options in paid:
            for saved, trail in options:
                current = frozenset(state)
                missing = saved
                assert len(live(current) - {missing}) <= 21
                for j in trail:
                    if j < 0:
                        assert missing == -j
                        missing = None
                    else:
                        assert missing not in full[j] and not full[j] & (
                            small.keys() - current
                        )
                        current = current | {j}
                    assert len(live(current) - {missing}) <= 21
                assert missing is None and current == small.keys()
        if inspect:
            inspect("reload", paid, live, full, small, arch["suffix"])
        if result:
            small, need = local(free + [third])
            path = list(prefix["order"])
            live.cache_clear()
        laws = []

        for n in range(6, len(path) + 1):
            target = frozenset(path[:n])

            @cache
            def ways(s, cap):
                if len(live(s)) > cap:
                    return 0
                if s == target:
                    return 1
                return sum(
                    ways(s | {j}, cap)
                    for j in target - s
                    if not full[j] & (small.keys() - s)
                )

            a, b = [ways(frozenset(), cap) for cap in (21, 100)]
            laws.append([n, a, b])

        # Critical descending pairs. Nonadjacent swaps change disjoint ideals.
        def orient(order, all_triples=False):
            rank = {v: i for i, v in enumerate(order)}
            holes = []

            def allowed(s, x):
                return not full[x] & (small.keys() - s) and len(live(s | {x})) <= 21

            @cache
            def sinks(s, t):
                if not s:
                    return 1
                z = 0
                for x in s:
                    r = s - {x}
                    if not allowed(r, x):
                        continue
                    if t and rank[x] > rank[t] and allowed(r, t):
                        continue
                    z += sinks(r, x)
                return z

            count = sinks(target, 0)
            for k in range(n - 2):
                for sub in combinations(order, k):
                    s = frozenset(sub)
                    if (
                        any(full[j] & (small.keys() - s) for j in sub)
                        or len(live(s)) > 21
                    ):
                        continue
                    for a, b, c in (
                        all_triples(order, 3) if all_triples else combinations(order, 3)
                    ):
                        if s & {a, b, c}:
                            continue
                        if not (
                            allowed(s, c)
                            and allowed(s, b)
                            and allowed(s | {c}, b)
                            and allowed(s | {c}, a)
                            and allowed(s | {c, b}, a)
                        ):
                            continue
                        if not ways(s | {a, b, c}, 21):
                            continue
                        if not (allowed(s, a) and allowed(s | {a}, b)):
                            holes.append([sub, a, b, c])
            return count, len(holes), holes if all_triples else holes[:1]

        audit = orient(path[:n])
        if inspect:
            inspect("priority", path, orient)
        alternatives = []
        if audit[:2] != (1, 0):
            from random import Random

            rng = Random(35)
            for _ in range(90):
                t = path[:n]
                rng.shuffle(t)
                z = orient(t)
                alternatives.append([t, z])
                if z[:2] == (1, 0):
                    break
        from .common import get

        prev = get("links")[len(result)]
        old = prev["orders"][-1][0] if prev["orders"] else path[: prev["window"][-1][0]]
        order = old + [i for i in path if i not in old]
        # Consecutive independent producers give actual swap cycles.
        from itertools import permutations

        def cycle(kind):
            for i in range(len(path) - kind + 1):
                seq = path[i : i + kind]
                if kind == 3:
                    blocks = list(permutations(seq))
                else:
                    blocks = [
                        a + b
                        for a in permutations(seq[:2])
                        for b in permutations(seq[2:])
                    ]
                if all(
                    all(
                        not full[j] & set(t[offset:])
                        and len(live(frozenset(path[:i] + list(t[: offset + 1])))) <= 21
                        for offset, j in enumerate(t)
                    )
                    for t in blocks
                ):
                    return [path[:i], seq, blocks]

        result.append(
            dict(
                window=laws,
                first=audit,
                orders=alternatives,
                inherited=[order, orient(order)],
                paid=paid,
                cycles=[cycle(3), cycle(4)],
            )
        )
    return result

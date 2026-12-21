"""Two adjacent rectangular fibres with fixed exterior transitions."""

from collections import Counter, defaultdict
from functools import cache, reduce
from operator import or_

from ..twentynine.union import u


def maximal(xs):
    out = []
    for x in sorted(set(xs), key=lambda j: (-j.bit_count(), j)):
        if x and all(x & ~y for y in out):
            out.append(x)
    return tuple(sorted(out))


def solve(t, states, rules):
    result = []

    def extend(held, steps, target, say, ask):
        groups = defaultdict(list)
        arrivals = defaultdict(list)
        graph = defaultdict(set)
        for k, r in held.items():
            a = k[0]
            groups[a].append(k)
            for i, h in enumerate(steps[k]):
                b = target(h)[0]
                if a != b:
                    arrivals[b].append((a, reduce(or_, r.values())))
                    graph[a].add(b)

        @cache
        def exterior(a, b):
            masks = list(held[groups[a][0]])
            votes = [reduce(or_, (ask(m, 1 << j) for m in masks)) for j in range(12)]
            sets = [0]
            for j in range(12):
                sets += [x | votes[j] for x in sets]
            opts = maximal(x for x, q in enumerate(sets) if not q & (q >> 1) & 5)
            for i in range(14):
                z = t[a | 1 << i]
                if z in (a, b):
                    continue
                choices = [
                    reduce(int.__and__, (held[k][m | 1 << i] for m in masks))
                    for k in groups[z]
                ]
                opts = maximal(x & y for x in opts for y in choices)
            need = maximal(
                [1 << j for j in range(12)] + [p for src, p in arrivals[a] if src != b]
            )
            return opts, need

        def covers(menu, need, cap):
            @cache
            def rec(rows, k):
                if not rows:
                    return {()}
                if not k:
                    return set()
                a = min(rows, key=lambda h: sum(not h & ~x for x in menu))
                out = set()
                for x in menu:
                    if not a & ~x:
                        out.update(
                            tuple(sorted((x, *v)))
                            for v in rec(tuple(h for h in rows if h & ~x), k - 1)
                        )
                return out

            return rec(need, cap)

        pairs = sorted(
            (a, b)
            for a in graph
            for b in graph[a]
            if a not in graph.get(b, ()) and len(groups[a]) > 1 and len(groups[b]) > 1
        )
        for a, b in pairs:
            k = len(groups[a]) + len(groups[b])
            left, need = exterior(a, b)
            right, must = exterior(b, a)
            # Enumerate target sets first. Restrict every source block
            # to one target, preserving all arrivals from the exterior.
            best = None
            for y in sorted(covers(right, maximal(need + must), k - 1)):
                opts = maximal(x & v for x in left for v in y)
                for x in covers(opts, need, k - len(y)):
                    z = len(x) + len(y), x, y
                    if best is None or z < best:
                        best = z
            result.append([a, b, k, best])

    cert = u.augment(t, states, rules, extend=extend)
    return dict(
        control=cert["states"],
        trials=len(result),
        profile=sorted(Counter(k - b[0] if b else -1 for a, z, k, b in result).items()),
        improved=[v for v in result if v[-1] and v[-1][0] < v[2]],
        examples=result[:3],
    )


def run(times, inputs):
    roots = u.get("union", u.XXV)["rows"]
    with u.TemporaryDirectory() as d:
        raw = u.check_output(
            [u.build(d, "union", u.HERE)], input=u.inputs_(roots, [7, 11]), text=True
        )
    data = iter(raw.splitlines())
    output = []
    for j in (7, 11):
        assert int(next(data)) == j
        for _ in range(129):
            next(data)
        rules = [tuple(map(int, next(data).split())) for _ in range(16384)]
        for _ in range(2):
            while next(data) != "-1":
                pass
        t, _ = u.old.partition(roots[j])
        output.append(solve(t, u.cover(t, rules), rules))
    return output

"""Reopen three adjacent fibres. Keep a separate destination per insertion."""

from collections import defaultdict
from functools import cache, reduce
from operator import or_

from ..thirty.union import maximal, u


def solve(t, states, rules, catalogue=False, record_destinations=False):
    answers = []

    def extend(held, steps, target, say, ask):
        groups = defaultdict(list)
        arrivals = defaultdict(list)
        destinations = defaultdict(list)
        graph = defaultdict(set)
        for k, r in held.items():
            a = k[0]
            groups[a].append(k)
            for i, h in enumerate(steps[k]):
                b = target(h)[0]
                if a != b:
                    if record_destinations:
                        destinations[b].append(target(h))
                    arrivals[b].append(
                        (a, tuple((m | 1 << i, v) for m, v in r.items()))
                    )
                    graph[a].add(b)

        @cache
        def domain(a):
            masks = sorted(held[groups[a][0]])
            assert all(sorted(held[z]) == masks for z in groups[a])
            index = {m: 12 * j for j, m in enumerate(masks)}
            close = {}
            # A mask reaches every one of its supersets inside this fibre.
            for m in masks:
                close[m] = sum(1 << index[h] for h in masks if m & h == m)
            outs = defaultdict(list)
            for i in range(14):
                b = t[a | 1 << i]
                assert all(t[m | 1 << i] == b for m in masks)
                if b != a:
                    outs[b].append(i)

            def pack(packet):
                return reduce(or_, (close[m] * v for m, v in packet), 0)

            full = sum(4095 << index[m] for m in masks)
            votes = [
                sum(
                    (ask(m, 1 << j) >> k & 1) << (index[m] + j)
                    for m in masks
                    for j in range(12)
                )
                for k in range(4)
            ]
            menu = maximal(
                full & ~(votes[x] | votes[y]) for x in (0, 1) for y in (2, 3)
            )
            transitions = []
            for b, edits in outs.items():
                for i in edits:
                    choices = maximal(
                        sum(held[k][m | 1 << i] << index[m] for m in masks)
                        for k in groups[b]
                    )
                    transitions.append((b, choices))
            return masks, index, pack, menu, transitions, outs

        @cache
        def allowed(a, other, skip=()):
            masks, idx, pack, menu, transitions, outs = domain(a)
            for i, (z, choices) in enumerate(transitions):
                if z not in other and (a, 0, i, z) not in skip:
                    menu = maximal(x & y for x in menu for y in choices)
            # Greatest closed subset of each available packet.
            opt = maximal(
                sum(
                    (
                        reduce(
                            int.__and__,
                            ((x >> idx[h]) & 4095 for h in masks if m & h == m),
                        )
                    )
                    << idx[m]
                    for m in masks
                )
                for x in menu
            )
            need = maximal(
                [pack([(m, 1 << j) for m in masks]) for j in range(12)]
                + [
                    pack(packet)
                    for i, (src, packet) in enumerate(arrivals[a])
                    if src not in other and (a, 1, i, src) not in skip
                ]
            )
            return opt, need

        @cache
        def cover(menu, need):
            if not need:
                return ()
            v = min(need, key=lambda y: sum(not y & ~x for x in menu))
            best = None
            for x in menu:
                if v & ~x:
                    continue
                q = cover(menu, tuple(y for y in need if y & ~x))
                if q is not None and (best is None or len(q) + 1 < len(best)):
                    best = (x, *q)
            return best

        # Recover the earlier failures with one common destination per block.
        raw = defaultdict(list)
        for k, r in held.items():
            for a0, h in enumerate(steps[k]):
                b = target(h)[0]
                if b != k[0]:
                    raw[b].append((k[0], reduce(or_, r.values())))
        result = []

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
                [1 << j for j in range(12)] + [p for src, p in raw[a] if src != b]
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

        pairs = [(a, b) for a, b, k, v in result if not v]
        assert len(result) == 16178 and len(pairs) == 1117
        from itertools import combinations

        for a, b in pairs:
            for c in sorted(graph.get(b, ())):
                if (
                    c in (a, b)
                    or a in graph.get(c, ())
                    or b in graph.get(c, ())
                    or len(groups[c]) == 1
                ):
                    continue
                region = (a, b, c)
                cap = sum(len(groups[v]) for v in region) - 1
                lower = {v: len(cover(*allowed(v, region))) for v in region}

                def scan(i, left, chosen, skip):
                    if i < 0:
                        return chosen
                    v = region[i]
                    if left < sum(lower[z] for z in region[: i + 1]):
                        return
                    menu, need = allowed(v, region, skip)
                    masks, idx, _, _, _, outs = domain(v)
                    for w in region[i + 1 :]:
                        for j in outs.get(w, ()):
                            wi = domain(w)[1]
                            pres = maximal(
                                sum(
                                    ((y >> wi[m | 1 << j]) & 4095) << idx[m]
                                    for m in masks
                                )
                                for y in chosen[w]
                            )
                            menu = maximal(x & y for x in menu for y in pres)
                    size = left - sum(lower[z] for z in region[:i])
                    for r in range(lower[v], min(size, len(menu)) + 1):
                        for subset in combinations(menu, r):
                            if all(any(not z & ~g for g in subset) for z in need):
                                res = scan(i - 1, left - r, {v: subset, **chosen}, skip)
                                if res:
                                    return res

                if sum(lower.values()) > cap:
                    continue
                orig = region
                restrictions = []
                for v in region:
                    restrictions.extend(
                        (v, 0, i, z)
                        for i, (z, _) in enumerate(domain(v)[4])
                        if z not in region
                    )
                    restrictions.extend(
                        (v, 1, i, z)
                        for i, (z, _) in enumerate(arrivals[v])
                        if z not in region
                    )

                def trial(r, skip):
                    nonlocal lower, region
                    region = r
                    lower = {v: len(cover(*allowed(v, r, skip))) for v in r}
                    size = sum(len(groups[v]) for v in r) - 1
                    return scan(len(r) - 1, size, {}, skip)

                if callable(catalogue):
                    answers.extend(
                        catalogue(
                            arrivals, groups, graph, domain, allowed, cover,
                            *([destinations] if record_destinations else []),
                        )
                    )
                    return

                if isinstance(catalogue, dict):
                    entry = catalogue[orig][:]
                    if any(
                        len(r) == 8 for k0, r in catalogue.items() if k0 != "additional"
                    ):
                        if entry[3] and {x[0] for x in entry[5]} in ({4}, {7}):
                            targets = set(v[-1] for v in entry[5])
                            trials = []
                            for src in sorted({q[-1] for q in restrictions if q[1]}):
                                todo = set(orig) | targets | {src}
                                order = []
                                while todo:
                                    v = next(
                                        v
                                        for v in sorted(todo)
                                        if not any(v in graph[w] for w in todo)
                                    )
                                    order.append(v)
                                    todo.remove(v)
                                trials.append([order, trial(tuple(order), ())])
                            if "additional" in catalogue:
                                entry.append(
                                    catalogue["additional"](
                                        trials,
                                        arrivals,
                                        groups,
                                        graph,
                                        trial,
                                        domain,
                                        allowed,
                                        cover,
                                    )
                                )
                            else:
                                entry.append(trials)
                        answers.append(entry)
                        allowed.cache_clear()
                        continue
                    if entry[3]:
                        todo = set(orig) | {h[-1] for h in restrictions if not h[1]}
                        order = []
                        while todo:
                            v = next(
                                v
                                for v in sorted(todo)
                                if not any(v in graph[w] for w in todo)
                            )
                            order.append(v)
                            todo.remove(v)
                        entry.append([order, trial(tuple(order), ())])
                    answers.append(entry)
                    allowed.cache_clear()
                    continue
                skip = ()
                critical = []
                assert not trial(orig, skip)
                for test in restrictions:
                    if not trial(orig, (*skip, test)):
                        skip += (test,)
                    else:
                        critical.append(test)
                for q in critical:
                    assert trial(orig, (*skip, q))
                reopened = None
                if critical:
                    z = critical[0][-1]
                    todo = set((*orig, z))
                    order = []
                    while todo:
                        v = next(
                            v
                            for v in sorted(todo)
                            if not any(v in graph[w] for w in todo)
                        )
                        order.append(v)
                        todo.remove(v)
                    reopened = [order, trial(tuple(order), ())]
                entry = [orig, cap, len(restrictions), critical, reopened]
                if catalogue and critical:
                    options = []
                    for q in restrictions:
                        v, kind, i, z = q
                        if kind:
                            continue
                        if not trial(orig, tuple(h for h in restrictions if h != q)):
                            edits = [j for part in domain(v)[5].values() for j in part]
                            options.append([edits[i], v, z])
                    assert options
                    pairs = []
                    for y in sorted(
                        set(h[-1] for h in restrictions if not h[1]) - {critical[0][-1]}
                    ):
                        todo = set((*orig, critical[0][-1], y))
                        order = []
                        while todo:
                            v = next(
                                v
                                for v in sorted(todo)
                                if not any(v in graph[w] for w in todo)
                            )
                            order.append(v)
                            todo.remove(v)
                        pairs.append([order, trial(tuple(order), ())])
                    entry.extend([options, pairs])
                answers.append(entry)
                allowed.cache_clear()

    cert = u.augment(t, states, rules, extend=extend)
    return dict(control=cert["states"], trials=len(answers), records=answers)


def run(times, inputs, catalogue=False, record_destinations=False):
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
        output.append(
            solve(
                t,
                u.cover(t, rules),
                rules,
                catalogue[len(output)] if isinstance(catalogue, list) else catalogue,
                record_destinations,
            )
        )
    return output

"""Exact unsigned residual DAG transports and measured local responses."""

from collections import defaultdict
from functools import cache
from copy import deepcopy
from ..fortyone.guide import c
from ..fortyone.isotypes import canonical


def run(times, inputs):
    _, _, plan = next(iter(c.schedules()))
    other = deepcopy(plan)
    assert sum(
        abs(v) == 50 for _, x, y in plan["ops"] for v in (x, y)
    ) == 1 and 50 not in map(abs, plan["outputs"])
    other["ops"][31:33] = [["+", 41, 34], ["+", 50, -37]]
    c.replay(other, list(range(19, 67)))
    assert canonical(plan)[0] != canonical(other)[0]
    third = deepcopy(plan)
    third["ops"][41:43] = [["+", 40, 34], ["+", 60, 36]]
    c.replay(third, list(range(19, 67)))
    assert canonical(plan)[0] != canonical(third)[0]
    return [audit(p, i, times) for i, p in enumerate((plan, other, third))]


def audit(plan, held, times):
    ops = {i: (abs(x), abs(y)) for i, (_, x, y) in enumerate(plan["ops"], 19)}
    assert all((x != y for x, y in ops.values()))
    outputs = set(map(abs, plan["outputs"]))
    full = sum((1 << i for i in ops))
    needs = {i: 1 << x | 1 << y for i, (x, y) in ops.items()}
    users = defaultdict(list)
    for i, (x, y) in ops.items():
        users[x].append(i)
        users[y].append(i)
    nodes = sorted(set(users) | set(ops) | outputs)
    use = {x: sum((1 << j for j in users[x])) + int(x in outputs) for x in nodes}

    @cache
    def profile(m):
        h = [0] * 4
        for x, u in use.items():
            if not m >> x & 1:
                h[min(3, (u & (m | 1)).bit_count())] += 1
        return tuple(h[1:])

    edges = {}

    @cache
    def solve(m):
        E = []
        for i, b in needs.items():
            if m >> i & 1 and (not b & m):
                y = m ^ 1 << i
                live = sum(profile(y))
                if live <= 17:
                    E.append((i, y, min(999, solve(y) + max(0, live - 14))))
        edges[m] = E
        return min((q for i, y, q in E), default=999) if m else 0

    optimum = solve(full) + max(0, sum(profile(full)) - 14)
    viable = [m for m in edges if solve(m) != 999]

    def stats(key):
        g = defaultdict(list)
        for m in viable:
            g[key[m]].append(m)
        return (
            len(g),
            sum((len(G) > 1 for G in g.values())),
            sum((len({solve(m) for m in G}) > 1 for G in g.values())),
        )

    def refine(k, ins, outs):
        p = {
            v: (
                k[v],
                tuple(sorted((k[x] for x in ins.get(v, ())))),
                tuple(sorted((k[x] for x in outs.get(v, ())))),
            )
            for v in k
        }
        rank = {a: j for j, a in enumerate(sorted(set(p.values())))}
        return {v: rank[a] for v, a in p.items()}

    col = {v: int(v in outputs) for v in nodes}

    for i in range(4):
        if i == 2:
            labels = col

        col = refine(col, ops, users)
    indices = [{} for _ in range(5)]
    classes = [{} for _ in indices]
    graphs = {}

    def intern(t, d):
        return d.setdefault(t, len(d))

    for m in viable:
        k = {
            i: (m >> i & 1, int(i in outputs))
            for i in nodes
            if m >> i & 1 or use[i] & (m | 1)
        }
        ins = {v: ops[v] for v in k if m >> v & 1}
        outs = {v: tuple((j for j in users[v] if j in ins)) for v in k}
        for r, D in enumerate(indices):
            k = {
                v: intern(
                    (
                        k[v],
                        tuple(sorted((k[x] for x in ins.get(v, ())))),
                        tuple(sorted((k[x] for x in outs[v]))),
                    ),
                    D,
                )
                for v in k
            }
            classes[r][m] = tuple(sorted(k.values()))
        graphs[m] = (k, ins, outs)

    def witness(m, n, graphs=graphs):
        k, ins, outs = graphs[m]
        h, pre, post = graphs[n]
        candidates = {x: {y for y in h if k[x] == h[y]} for x in k}
        mapping = {}
        used = set()

        def visit():
            if len(mapping) == len(k):
                return True
            x = min(
                (x for x in k if x not in mapping),
                key=lambda x: len(candidates[x] - used),
            )
            for y in sorted(candidates[x] - used):
                if any(
                    (
                        (a in ins.get(x, ())) != (b in pre.get(y, ()))
                        or (a in outs[x]) != (b in post[y])
                        for a, b in mapping.items()
                    )
                ):
                    continue
                mapping[x] = y
                used.add(y)
                if visit():
                    return True
                used.remove(y)
                del mapping[x]
            return False

        if not visit():
            return None
        assert len(set(mapping.values())) == len(h) == len(k)
        for x, y in mapping.items():
            assert (m >> x & 1, x in outputs) == (n >> y & 1, y in outputs)
            assert sorted((mapping[a] for a in ins.get(x, ()))) == sorted(
                pre.get(y, ())
            )
        return mapping

    def group(key):
        out = defaultdict(list)
        for m in viable:
            out[key[m]].append(m)
        return list(out.values())

    exact = []
    for G in group(classes[-1]):
        sub = []
        for m in G:
            for H in sub:
                z = witness(m, H[0])
                if z is not None:
                    assert sorted(((z[i], q) for i, y, q in edges[m])) == sorted(
                        ((i, q) for i, y, q in edges[H[0]])
                    )
                    H.append(m)
                    break
            else:
                sub.append([m])
        exact.extend(sub)
    cid = {m: i for i, G in enumerate(exact) for m in G}

    mix = []
    for layer in classes:
        gr = group(layer)

        def transitions(m):
            return tuple(sorted((q, cid.get(y, -1)) for i, y, q in edges[m]))

        mix.append(
            [
                *stats(layer),
                sum(len({cid[x] for x in G}) > 1 for G in gr),
                sum(len({transitions(x) for x in G}) > 1 for G in gr),
            ]
        )
    from time import process_time
    from ..fortyone.guide import coords, hyp

    if not viable:
        return dict(optimum=optimum)
    # Determine the fewest single colour counts needed to distinguish
    # all unequal menus after three rounds. Classes are interned jointly.
    pairs = []
    from itertools import combinations

    for g in group(classes[2]):
        for a, b in combinations(g, 2):
            if transitions(a) != transitions(b):
                pairs.append([a, b])
    candidates = defaultdict(int)
    for i, (a, b) in enumerate(pairs):
        from collections import Counter

        x, y = map(Counter, (classes[3][a], classes[3][b]))
        for z in x.keys() | y.keys():
            if x[z] != y[z]:
                candidates[z] |= 1 << i
    D = {0: []}
    for v, h in sorted(candidates.items()):
        for a, p in list(D.items()):
            if (a | h) not in D or len(D[a | h]) > len(p) + 1:
                D[a | h] = p + [v]
    selected = D[(1 << len(pairs)) - 1]
    shapes = {code: pat for pat, code in indices[3].items() if code in selected}
    decisions = []
    for rule in ("live", "profile", "distance", "ordered"):
        reads = 0
        start = process_time()

        @cache
        def ready(m):
            nonlocal reads
            out = []
            for i, b in needs.items():
                if m >> i & 1 and not b & m:
                    reads += 1
                    y = m ^ (1 << i)
                    if sum(profile(y)) <= 17:
                        out.append((i, y))
            return out

        @cache
        def risk(m):
            if not m:
                return True
            return any(risk(y) for i, y in ready(m))

        @cache
        def features(m):
            # Histogram of transported successor classes by immediate
            # pressure. A class enters only after a paid completion test.
            h = [1] * 5
            for i, y in ready(m):
                h[min(3, max(0, sum(profile(y)) - 14)) if risk(y) else 4] += 2
            return tuple(h)

        @cache
        def point(m):
            return coords(features(m))[2]

        @cache
        def select(m):
            feasible = [(i, y) for i, y in ready(m) if risk(y)]
            level = min(sum(profile(y)) for i, y in feasible)
            ties = [(i, y) for i, y in feasible if sum(profile(y)) == level]
            if len(ties) == 1:
                return ties[0]

            def score(v):
                i, y = v
                if rule == "live":
                    return labels[i], i
                h = features(y)
                if rule == "profile":
                    return h[4], -h[0], h[3], labels[i], i
                if rule == "ordered":
                    return tuple(reversed(h[1:])), labels[i], i
                return h[4], round(hyp(point(y), point(0)), 10), labels[i], i

            return min(ties, key=score)

        x = full
        path = []
        bill = sum(profile(x)) - 14
        while x:
            i, x = select(x)
            bill += max(0, sum(profile(x)) - 14)
            path.append(i)
        c.replay(plan, path)
        walk = reads
        loss = mistakes = 0
        for m in viable:
            if len(edges[m]) < 2:
                continue
            i, y = select(m)
            delta = max(sum(profile(y)) - 14, 0) + solve(y) - solve(m)
            mistakes += delta > 0
            loss += delta
        times[str(held) + rule] = process_time() - start
        decisions.append([rule, bill, walk, path, reads, mistakes, loss])
    # Include the fourth-round patterns as well as local colour IDs.
    return dict(
        optimum=optimum,
        viable=len(viable),
        mix=mix,
        classes=len(exact),
        collisions=pairs,
        counts=sorted(candidates.items()),
        selected=selected,
        shapes=shapes,
        decisions=decisions,
    )

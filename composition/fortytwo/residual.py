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

    def next_obs(labels, layers):
        k = {m: (m.bit_count(), profile(m)) for m in edges}
        rows = [stats(k)]
        for _ in range(layers):
            idx = {}
            k = {
                m: idx.setdefault(
                    (k[m], tuple(sorted(((labels[i], k[y]) for i, y, q in E)))),
                    len(idx),
                )
                for m, E in edges.items()
            }
            rows.append(stats(k))
        return rows

    control = next_obs({i: i for i in ops}, 2)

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
    static = []
    for i in range(4):
        if i == 2:
            labels = col
        static.append([len({col[x] for x in ops}), next_obs(col, 3)])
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

    def trial(r, delta=False):
        saved = {}
        predecessor = {}
        updates = 0
        calls = hits = compared = arcs = 0
        store = defaultdict(list)
        temp = {}

        @cache
        def shape(m):
            h = [0] * 4
            for x, u in use.items():
                if not m >> x & 1:
                    h[min(3, (u & (m | 1)).bit_count())] += 1
            return sum(h[1:])

        tables = [{} for _ in range(r)]

        @cache
        def evaluate(m):
            nonlocal updates, calls, hits, compared, arcs
            calls += 1
            if r:
                k = {
                    v: (m >> v & 1, int(v in outputs))
                    for v in nodes
                    if m >> v & 1 or use[v] & (m | 1)
                }
                ins = {v: ops[v] for v in k if m >> v & 1}
                outs = {v: tuple((j for j in users[v] if j in ins)) for v in k}

                dirty = set(k)
                if delta and m != full:
                    parent, v = predecessor[m]
                    dirty = ({v} | set(ops[v]) | set(users[v])) & k.keys()
                levels = []
                for depth, D in enumerate(tables):
                    h = {
                        v: intern(
                            (
                                k[v],
                                tuple(sorted(k[x] for x in ins.get(v, ()))),
                                tuple(sorted(k[x] for x in outs[v])),
                            ),
                            D,
                        )
                        for v in dirty
                    }
                    updates += len(h)
                    if delta and m != full:
                        h.update(
                            {x: saved[parent][depth][x] for x in k if x not in dirty}
                        )
                        dirty |= {y for x in dirty for y in (*ins.get(x, ()), *outs[x])}
                    k = h
                    levels.append(h)
                if delta:
                    saved[m] = levels
                key = tuple(sorted(k.values()))
                temp[m] = (k, ins, outs)
                for x, result in store[key]:
                    compared += 1
                    if witness(m, x, temp) is not None:
                        hits += 1
                        return result
            best = 999 if m else 0
            for i, b in needs.items():
                if m >> i & 1 and (not b & m):
                    y = m ^ 1 << i
                    live = shape(y)
                    if live <= 17:
                        arcs += 1
                        if delta:
                            predecessor[y] = (m, i)
                        best = min(best, evaluate(y) + max(0, live - 14))
            if r:
                store[key].append((m, best))
            return best

        start = process_time()
        price = evaluate(full) + max(0, shape(full) - 14)
        cpu = process_time() - start
        assert price == optimum
        times[f"{held}/{r}/{delta}"] = cpu
        return [calls - hits, arcs, hits, compared, updates]

    runs = [trial(0), trial(3), trial(4), trial(4, True)]
    assert runs[2][:4] == runs[3][:4], runs
    from ..fortyone.guide import coords, hyp

    def distance(y):
        def point(z):
            return coords(tuple(2 * h + 1 for h in profile(z)))[2]

        return round(hyp(point(y), point(0)), 10)

    def select(m, rule):
        # Rebuild legal candidates from the cut, including hopeless continuations.
        reads = 0

        def menu(x):
            nonlocal reads
            options = []
            for i, b in needs.items():
                if x >> i & 1 and not x & b:
                    reads += 1
                    y = x ^ (1 << i)
                    if sum(profile(y)) <= 17:
                        options.append((i, y))
            return options

        choices = menu(m)
        if not choices:
            return None, reads
        cheapest = min(sum(profile(y)) for i, y in choices)

        def score(i, y):
            level = sum(profile(y))
            if rule == "live":
                return (level,)
            if rule == "klein":
                return (distance(y),)
            if rule == "gated" and level > cheapest:
                return level, 0, 0
            if (
                rule == "gated"
                and sum(sum(profile(z)) == cheapest for _, z in choices) == 1
            ):
                return level, 0, 0
            lower = min([distance(z) for _, z in menu(y)] or [1 if not y else 999])
            return (
                (level, lower, distance(y)) if rule == "gated" else (lower, distance(y))
            )

        return min((score(i, y), labels[i], i, y) for i, y in choices)[-1], reads

    policies = {}
    for rule in ["live", "klein", "gated", "always"]:
        reads = dead = loss = sub = 0
        for m in viable:
            if len(edges[m]) < 2:
                continue
            y, n = select(m, rule)
            reads += n
            gap = next(q for _, z, q in edges[m] if z == y)
            if gap == 999:
                dead += 1
            else:
                sub += int(gap > solve(m))
                loss += gap - solve(m)
        x = full
        path = []
        cost = max(0, sum(profile(x)) - 14)
        paid = 0
        while x:
            y, n = select(x, rule)
            paid += n
            if y is None:
                break
            path.append((x ^ y).bit_length() - 1)
            cost += max(0, sum(profile(y)) - 14)
            x = y
        policies[rule] = [reads, dead, sub, loss, paid, cost if not x else None, path]
    return dict(
        optimum=optimum,
        viable=len(viable),
        named=control,
        static=static,
        mix=mix,
        exact=len(exact),
        verified=sum(len(edges[m]) for G in exact for m in G[1:]),
        runs=runs,
        policies=policies,
    )

"""Recolour a connected two-colour component of a predecessor."""

from itertools import combinations

from ..thirtyfive.common import get
from ..thirtyone.rdic import engine, reach, solve


def run(
    times,
    inputs,
    split_source=11372,
    coupled=False,
    audit=None,
    *,
    trial_limit=None,
    audit_singles=None,
    reference=None,
    plan_singles=None,
):
    rows, offers, opt = engine(3)
    keys = reach(rows, offers, credits=3)
    for addr, width, report, blocks in get("rdic")[-1:]:
        grouped = {}
        for (k, i), b in keys.items():
            if addr >= 0 and i != addr:
                continue
            u = grouped.setdefault((k, addr if i != split_source else i), [0] * 4)
            for t, v in enumerate(b):
                u[t] |= v

        def colors(groups, adj, col):
            width = max(x.bit_length() for v in groups for x in v)
            g = [sum(x << (width * i) for i, x in enumerate(v)) for v in groups]
            n = max(col.values()) + 1

            def score(v):
                return sum((a & b).bit_count() for a, b in combinations(v, 2))

            blocks = [0] * n
            for i, j in col.items():
                blocks[j] |= g[i]
            best = score(blocks)
            answers = {tuple(sorted(blocks)): col}
            part = {}

            def walk(b):
                nonlocal best
                val = score(b)
                if val >= best:
                    return
                if len(part) == len(g):
                    if val < best:
                        best = val
                        answers.clear()
                    answers.setdefault(tuple(sorted(b)), part.copy())
                    return

                def forbidden(i):
                    return {part[j] for j in adj[i] if j in part}

                i = max(
                    (i for i in col if i not in part),
                    key=lambda i: (len(forbidden(i)), len(adj[i]), g[i].bit_count()),
                )
                for j in range(min(n, len(set(part.values())) + 1)):
                    if j in forbidden(i):
                        continue
                    part[i] = j
                    walk(b[:j] + [b[j] | g[i]] + b[j + 1 :])
                    del part[i]

            walk([0] * n)
            return sorted(
                [(score(b), q) for b, q in answers.items()], key=lambda x: x[0]
            )

        from ..fortyfive.common import get as control

        ref = (
            reference
            if reference is not None
            else next(r[-1] for source, r in control("rdic") if source == split_source)
        )
        targets = {tuple(z[0]) for z in ref[-1] if z[3] > z[4]}
        boundary = {}
        cache = {}
        memo = {}
        trials = []
        snapshot = {}

        def evaluate(edit=None):
            costs = []

            def inspect(addr, g, adj, col):
                key = addr, tuple(g)
                if key not in memo:
                    memo[key] = colors(g, adj, col)[0][1]
                c = memo[key].copy()
                if edit and addr in edit:
                    c.update(edit[addr])
                    assert all(c[j] != c[i] for i in c for j in adj[i])
                packed = [[0] * 4 for _ in range(1 + max(c.values()))]
                for i, j in c.items():
                    for k, v in enumerate(g[i]):
                        packed[j][k] |= v
                value = sum(
                    (x & y).bit_count()
                    for a, b in combinations(packed, 2)
                    for x, y in zip(a, b)
                )
                costs.append((addr, value, tuple(g)))
                if not edit:
                    snapshot[addr] = g, adj, c
                return c

            z = solve(
                grouped,
                offers,
                opt,
                optimize=inspect,
                boundary=boundary,
                coloring_cache=cache,
            )
            return (
                z["width"],
                sum(t[1] for t in costs),
                {a: (v, g) for a, v, g in costs},
            )

        width, bill, base = evaluate()
        assert (width, bill) == tuple(ref[1:3])
        for addr, (g, adj, c) in snapshot.items():
            dest = sorted(
                {
                    y
                    for x, fee, u, v, t in offers(addr[0])
                    for y in (u, v)
                    if y in targets or coupled and any(k[0] == y for k in snapshot)
                }
            )
            if not dest:
                continue
            if trial_limit is not None:
                if len(trials) > trial_limit:
                    continue
            elif coupled and not set(dest) & targets and len(trials) > 40:
                continue
            changesets = set()
            for l, h in combinations(range(1 + max(c.values())), 2):
                todo = {i for i in c if c[i] in (l, h)}
                while todo:
                    comp = [min(todo)]
                    for v in comp:
                        todo.remove(v)
                        comp.extend(sorted(set(adj[v]) & todo - set(comp)))
                    if len(comp) == sum(x in (l, h) for x in c.values()):
                        continue
                    changesets.add(tuple(sorted((i, h + l - c[i]) for i in comp)))
            for patch in sorted(changesets, key=lambda z: (len(z), z)):
                if plan_singles is not None:
                    trials.append([addr, patch, dest])
                    continue
                w, b, q = evaluate({addr: patch})
                changes = [
                    [a, base[a][0], r, len(G)]
                    for a, (r, G) in q.items()
                    if (r, G) != base[a]
                ]
                trials.append([addr, patch, dest, w, b, changes])
        if plan_singles is not None:
            return plan_singles(
                evaluate, snapshot, trials, base, (boundary, cache, memo)
            )
        if audit_singles:
            return audit_singles(
                evaluate, snapshot, trials, base, (boundary, cache, memo)
            )
        if coupled:
            pairs = []
            for (x, a, d, *_), (y, b, e, *_) in combinations(trials, 2):
                if x == y or d == e or not (set(d) | set(e)) & targets:
                    continue
                if len(pairs) >= 128:
                    break
                w, r, q = evaluate({x: a, y: b})
                pairs.append(
                    [
                        x,
                        a,
                        y,
                        b,
                        w,
                        r,
                        [
                            [k, base[k][0], v, len(G)]
                            for k, (v, G) in q.items()
                            if (v, G) != base[k]
                        ],
                    ]
                )
            if audit:
                return audit(
                    evaluate, snapshot, trials, pairs, base, (boundary, cache, memo)
                )
            return dict(width=width, bill=bill, tests=pairs)
        return dict(width=width, bill=bill, tests=trials)

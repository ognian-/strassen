"""Reopen all incoming parent colours of the first shared position."""

from ..thirtyone.rdic import engine, reach, solve
from itertools import combinations
from .common import get


def run(times, inputs):
    rows, offers, opt = engine(3)
    keys = reach(rows, offers, credits=3)
    out = []
    for addr, width, report, blocks in get("rdic"):
        grouped = {}
        for (k, i), b in keys.items():
            if addr >= 0 and i != addr:
                continue
            u = grouped.setdefault((k, addr), [0] * 4)
            for t, v in enumerate(b):
                u[t] |= v
        target = tuple(next(p[0] for p, a, b, _ in report if b))
        menus = {}

        def source(k):
            return any(target in (u, v) for x, c, u, v, ts in offers(k))

        def colors(groups, adj, col, all_):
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
                if not all_ and val >= best:
                    return
                if len(part) == len(g):
                    if val < best:
                        best = val
                        if not all_:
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

        def go(change=None, index=0):
            costs = {}
            proof = []

            def optimize(address, groups, adj, col):
                k, i = address
                val, q = colors(groups, adj, col, False)[0]
                if change is None:
                    if source(k):
                        menus[k] = colors(groups, adj, col, True)
                if k == change:
                    val, q = menus[k][index]
                costs[k] = val
                if k == target:
                    for j, others in enumerate(adj):
                        for t in others:
                            shared = [a & b for a, b in zip(groups[j], groups[t])]
                            if any(shared):
                                proof.append([groups[j], groups[t], shared])
                return q

            z = solve(grouped, offers, opt, optimize=optimize)
            assert z["width"] == width
            return [costs[target], sum(costs.values()), proof[:1]]

        base = go()
        assert base[1] == sum(v[2] for v in report)
        trials = []
        for k, options in menus.items():
            if len(options) > 200:
                trials.append([k, len(options), []])
                continue
            trials.append([k, len(options), [go(k, i) for i in range(len(options))]])
        out.append(
            [
                addr,
                target,
                base,
                trials,
                [(k, len(v)) for (k, i), v in grouped.items() if source(k)],
            ]
        )
    return out

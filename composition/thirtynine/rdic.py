"""Reopen all incoming parent colours of the first shared position."""

from ..thirtyone.rdic import engine, reach, solve
from itertools import combinations
from ..thirtyfive.common import get


def run(times, inputs):
    rows, offers, opt = engine(3)
    keys = reach(rows, offers, credits=3)
    out = []
    from collections import Counter

    for addr, width, report, blocks in get("rdic"):
        hist = Counter()
        sample = []
        grouped = {}
        for (k, i), b in keys.items():
            if addr >= 0 and i != addr:
                continue
            u = grouped.setdefault((k, addr), [0] * 4)
            for t, v in enumerate(b):
                u[t] |= v
        target = tuple(next(p[0] for p, a, b, _ in report if b))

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
            if all_:
                from itertools import permutations

                for _, q in list(answers.items()):
                    for i, j in permutations(sorted(q), 2):
                        # Move i into an existing owner while j detaches.
                        for u in sorted(set(q.values()) - {q[i]}):
                            alt = dict(q)
                            alt[i] = u
                            alt[j] = n
                            clash = next(
                                (
                                    (a, b)
                                    for a in [i, j]
                                    for b in sorted(adj[a])
                                    if alt[a] == alt[b]
                                ),
                                None,
                            )
                            if clash:
                                hist["clash"] += 1
                                if not sample:
                                    sample.append([i, j, u, n, clash])
                                continue
                            blocks = [0] * (n + 1)
                            for a, b in alt.items():
                                blocks[b] |= g[a]
                            if all(blocks):
                                hist["pass"] += 1
                                answers.setdefault(tuple(sorted(blocks)), alt)
                            else:
                                hist["vacated"] += 1
            return sorted(
                [(score(b), q) for b, q in answers.items()], key=lambda x: x[0]
            )

        affected = {target}
        parents = []
        for _ in range(3):
            new = {
                k
                for k, i in grouped
                if k not in affected
                and any(u in affected or v in affected for x, c, u, v, ts in offers(k))
            }
            parents.append(sorted(new))
            affected |= new
        saved = {}
        boundary = {}

        def go(index):
            costs = {}
            cert = []
            choices = []
            spent = False

            def optimize(address, groups, adj, col):
                nonlocal spent
                k, i = address
                all_ = k in affected and k != target and not spent
                key = (k, tuple(groups), all_)
                if key not in saved:
                    saved[key] = colors(groups, adj, col, all_)
                menu = saved[key]
                pos = 0
                if all_:
                    if len(choices) < len(index):
                        pos = index[len(choices)]
                    choices.append([k, len(menu), pos])
                val, q = menu[pos]
                if max(q.values()) > max(col.values()):
                    spent = True
                costs[k] = val
                if k == target:
                    for j, others in enumerate(adj):
                        for t in others:
                            shared = [a & b for a, b in zip(groups[j], groups[t])]
                            if any(shared):
                                cert.append([groups[j], groups[t], shared])
                return q

            z = solve(grouped, offers, opt, optimize=optimize, boundary=boundary)
            return [
                choices,
                z["width"],
                costs[target],
                sum(costs.values()),
                cert[:1],
                z["observations"],
            ]

        trials = []
        pending = [[]]
        while pending and len(trials) < 160:
            ix = pending.pop()
            row = go(ix)
            trials.append(row)
            if len(trials) == 2:
                boundary.clear()
                assert go(ix) == row
            path = []
            for j, (k, n, cur) in enumerate(row[0]):
                if j >= len(ix):
                    pending.extend(path + [p] for p in range(n - 1, 0, -1))
                path.append(cur)
        assert all(x[1] >= x[-1] for x in trials)
        out.append([addr, parents, trials, len(pending), dict(hist), sample])
    return out

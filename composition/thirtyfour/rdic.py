from ..thirtyone.rdic import engine, reach, solve
from itertools import combinations


def run(times, inputs):
    rows, offers, opt = engine(3)
    keys = reach(rows, offers, credits=3)
    out = []
    for addr in [10854, -1]:
        grouped = {}
        for (k, i), b in keys.items():
            if addr >= 0 and i != addr:
                continue
            u = grouped.setdefault((k, addr), [0] * 4)
            for t, v in enumerate(b):
                u[t] |= v
        report = []

        def minimize(address, groups, adj, col):
            n = max(col.values()) + 1
            width = max(x.bit_length() for v in groups for x in v)
            g = [sum(x << (width * i) for i, x in enumerate(v)) for v in groups]

            def score(v):
                return sum((a & b).bit_count() for a, b in combinations(v, 2))

            blocks = [0] * n
            for i, j in col.items():
                blocks[j] |= g[i]
            best = score(blocks)
            if not best:
                return col
            orig = best
            sol = col
            part = {}
            visits = 0

            def walk(b):
                nonlocal sol, best, visits
                visits += 1
                val = score(b)
                if val >= best:
                    return
                if len(part) == len(g):
                    best = val
                    sol = part.copy()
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
            report.append([address, orig, best, visits])
            return sol

        result = solve(grouped, offers, opt, optimize=minimize)
        out.append([addr, result["width"], report, result["blocks"]])
    return out

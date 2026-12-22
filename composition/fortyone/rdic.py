"""Bound duplicated observations by incompatible incoming pairs."""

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
        grouped = {}
        for (k, i), b in keys.items():
            if addr >= 0 and i != addr:
                continue
            u = grouped.setdefault((k, addr), [0] * 4)
            for t, v in enumerate(b):
                u[t] |= v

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
                # Bipartitions are complete only for classes up to size sixteen.
                for _, q in list(answers.items()):
                    for u in sorted(set(q.values())):
                        ids = sorted(i for i in q if q[i] == u)
                        if len(ids) > 16:
                            hist["wide"] += 1
                            continue
                        for mask in range(1, 1 << (len(ids) - 1)):
                            alt = dict(q)
                            for b, i in enumerate(ids):
                                if mask >> b & 1:
                                    alt[i] = n
                            blocks = [0] * (n + 1)
                            for a, b in alt.items():
                                blocks[b] |= g[a]
                            if all(blocks):
                                hist["pass"] += 1
                                answers.setdefault(tuple(sorted(blocks)), alt)
            return sorted(
                [(score(b), q) for b, q in answers.items()], key=lambda x: x[0]
            )

        evidence = []

        def inspect(address, groups, adj, col):
            if optimize:
                col = colors(groups, adj, col, False)[0][1]
            packed = {}
            for i, j in col.items():
                packed[j] = [x | y for x, y in zip(packed.get(j, [0] * 4), groups[i])]
            actual = sum(
                (x & y).bit_count()
                for a, b in combinations(packed.values(), 2)
                for x, y in zip(a, b)
            )
            pairs = []
            forced = [0] * 4
            for i, row in enumerate(adj):
                for j in row:
                    if i >= j:
                        continue
                    y = [a & b for a, b in zip(groups[i], groups[j])]
                    if any(y):
                        size = sum(
                            a.bit_count() + b.bit_count()
                            for a, b in zip(groups[i], groups[j])
                        )
                        pairs.append((size, i, j, y))
                        forced = [a | b for a, b in zip(forced, y)]
            lower = sum(x.bit_count() for x in forced)
            assert lower <= actual
            if actual:
                witness = []
                left = forced[:]
                for size, i, j, v in sorted(pairs):
                    if any(a & b for a, b in zip(left, v)):
                        witness.append([size, groups[i], groups[j], v])
                        left = [a & ~b for a, b in zip(left, v)]
                assert not any(left)
                evidence.append(
                    [
                        address[0],
                        len(groups),
                        len(packed),
                        actual,
                        lower,
                        len(pairs),
                        witness,
                    ]
                )
            hist["instances"] += 1
            hist["pairs"] += sum(map(len, adj)) // 2
            return col

        boundary = {}
        for optimize in (False, True):
            evidence = []
            hist.clear()
            z = solve(grouped, offers, opt, optimize=inspect, boundary=boundary)
            out.append(
                [
                    addr,
                    z["width"],
                    sum(t[3] for t in evidence),
                    sum(t[4] for t in evidence),
                    dict(hist),
                    evidence,
                ]
            )
    return out

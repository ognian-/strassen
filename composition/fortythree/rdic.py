"""Price duplicated observations with incompatible pairs and triples."""

from ..thirtyone.rdic import engine, reach, solve
from itertools import combinations
from ..thirtyfive.common import get


def run(times, inputs, split_source=None, capture=False):
    rows, offers, opt = engine(3)
    keys = reach(rows, offers, credits=3)
    out = []
    from collections import Counter

    addresses = {}
    for (k, i), b in keys.items():
        addresses.setdefault(k, {})[i] = b
    for addr, width, report, blocks in get("rdic")[-1:]:
        hist = Counter()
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

        evidence = []

        def inspect(address, groups, adj, col):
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
            triple = [0] * 4
            implicated = set()
            for _, i, j, y in pairs:
                for k in set(adj[i]) & set(adj[j]):
                    z = [a & b for a, b in zip(y, groups[k])]
                    if any(z):
                        implicated.update([i, j, k])
                        triple = [a | b for a, b in zip(triple, z)]
            # Every forced triple pays three instead of one.
            extra = 2 * sum(x.bit_count() for x in triple)
            lower += extra
            hist["triple_increment"] += extra
            if optimize and actual > lower:
                trial = colors(groups, adj, col)[0][1]
                hist["slack"] += 1
                if trial != col:
                    hist["recoloured"] += 1
                col = trial
                packed = {}
                for i, j in col.items():
                    packed[j] = [
                        x | y for x, y in zip(packed.get(j, [0] * 4), groups[i])
                    ]
                actual = sum(
                    (x & y).bit_count()
                    for a, b in combinations(packed.values(), 2)
                    for x, y in zip(a, b)
                )
            assert lower <= actual
            if actual:
                # A pair crosses source addresses if no one address
                # contains both complete input blocks.
                def sources(v):
                    return sorted(
                        i
                        for i, row in addresses[address[0]].items()
                        if all(not x & ~y for x, y in zip(v, row))
                    )

                prices = []
                for i, j in combinations(sorted(packed), 2):
                    for r, (x, y) in enumerate(zip(packed[i], packed[j])):
                        q = x & y
                        while q:
                            b = q & -q
                            q -= b
                            opts = []
                            for lft in col:
                                if col[lft] != i or not groups[lft][r] & b:
                                    continue
                                for right in adj[lft]:
                                    if col[right] != j or not groups[right][r] & b:
                                        continue
                                    a, c = groups[lft], groups[right]
                                    U, V = sources(a), sources(c)
                                    opts.append(
                                        [sum(x.bit_count() for x in a + c), a, c, U, V]
                                    )
                            forced = [
                                t
                                for t in opts
                                if t[3] and t[4] and set(t[3]).isdisjoint(t[4])
                            ]
                            prices.append(
                                [
                                    i,
                                    j,
                                    r,
                                    b,
                                    min(opts, default=None),
                                    min(forced, default=None),
                                ]
                            )
                assert len(prices) == actual
                evidence.append(
                    [address[0], len(groups), len(packed), actual, lower, prices]
                )
                if capture and optimize and actual > lower:
                    evidence[-1].append(
                        [
                            groups,
                            [sorted(row) for row in adj],
                            [col[i] for i in range(len(groups))],
                        ]
                    )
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

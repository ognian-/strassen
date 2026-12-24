"""Worst-case row probes after erasing columns of the signed box keys."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, zip_longest

from ..fortyfive.jones import search


def bits(m):
    while m:
        yield (m & -m).bit_length() - 1
        m &= m - 1


def minimize(masks):
    minimal = []
    for mask in sorted(set(masks), key=lambda q: (q.bit_count(), q)):
        if all(mask & m != m for m in minimal):
            minimal.append(mask)

    @cache
    def solve(left):
        if not left:
            return (0,)
        # Branch on the first unseparated pair. Equal columns share a suffix search.
        best = 10000
        out = set()
        for i in bits(left[0]):
            b = 1 << i
            v = solve(tuple(m for m in left if not m & b))
            k = 1 + v[0].bit_count()
            if k < best:
                out = set()
                best = k
            if k == best:
                out.update(w | b for w in v)
        return tuple(sorted(out))

    ans = solve(tuple(minimal))
    return {
        "obligations": minimal,
        "minimum": ans[0].bit_count(),
        "ties": len(ans),
        "first": [list(bits(x)) for x in ans[:5]],
    }


def compare(groups):
    boxes = {}
    ids = {}
    sigs = {}
    for i, G in enumerate(groups):
        for j, r in enumerate(G):
            w = r[1:11]
            rows = [r[t : t + 11] for t in range(11, len(r), 11)]
            sigs[i, j] = tuple(
                ids.setdefault((b, tuple(sorted(abs(q[m]) for q in rows))), len(ids))
                for m, b in enumerate(w)
            )
            boxes[i, j] = [
                (2 * q[10] + sum(x * y for x, y in zip(w, q)), tuple(map(abs, q[:10])))
                for q in rows
            ]
    total = max(map(len, boxes.values()))
    address = (total - 1).bit_length()
    output = []
    for erasures in range(5, 11):
        columns = defaultdict(list)
        for k, w in sigs.items():
            for h in combinations(range(10), 10 - erasures):
                columns[tuple(sorted(w[j] for j in h))].append((k, h))
        masks = Counter()
        public = Counter()
        costs = Counter()
        witness = {}
        worst = None
        corrupt = []
        for G in columns.values():
            if len({k for k, h in G}) <= 1:
                continue
            entries = [
                tuple(sorted((b, tuple(sorted(v[j] for j in h))) for b, v in boxes[k]))
                for k, h in G
            ]
            if erasures == 10:
                hits = {}
                for gi, e in zip(G, entries):
                    if e in hits:
                        corrupt.append([hits[e], gi])
                    hits[e] = gi
                if corrupt:
                    break
            obligations = {}
            common = (1 << total) - 1
            for i, j in combinations(range(len(G)), 2):
                if G[i][0] == G[j][0]:
                    continue
                m = sum(
                    1 << l
                    for l, (a, b) in enumerate(zip_longest(entries[i], entries[j]))
                    if a != b
                )
                if not m:
                    corrupt.append([G[i], G[j]])
                    continue
                masks[m] += 1
                witness.setdefault(m, [G[i], G[j]])
                common &= m
                obligations[i, j] = m
            if corrupt:
                continue
            if common:
                costs[1] += 1
                public[common] += len(G)
                continue

            def policy(E, obligations=obligations, entries=entries):
                if not E:
                    return 0
                bits0 = (1 << total) - 1
                for e in E:
                    bits0 &= obligations[e]
                if bits0:
                    return 1
                best = len(E) + 1
                for j in range(total):
                    groups = defaultdict(list)
                    for e in E:
                        if not obligations[e] >> j & 1:
                            u = entries[e[0]]
                            groups[u[j] if j < len(u) else None].append(e)
                    if len(groups) == 1 and len(next(iter(groups.values()))) == len(E):
                        continue
                    best = min(
                        best, 1 + max((policy(g) for g in groups.values()), default=0)
                    )
                    if best == 2:
                        break
                return best

            k = policy(list(obligations))
            costs[k] += 1
            worst = G
        row = {
            "erased": erasures,
            "columns": len(columns),
            "pairs": sum(masks.values()),
            "collisions": len(corrupt),
            "first": corrupt[:3],
        }
        if not corrupt:
            fixed = minimize(masks)
            fixed["witnesses"] = [witness[m] for m in fixed["obligations"]]
            if len(costs) == 1 and 1 in costs:
                choice = minimize(public)
                options = []
                for x in choice["first"]:
                    demand = Counter()
                    for m, k in public.items():
                        demand[next(i for i in x if m >> i & 1)] += k
                    options.append([x, sorted(demand.items())])
                row.update(conditional=choice, usage=options)
            row.update(
                fixed=fixed,
                adaptive=sorted(costs.items()),
                example=worst,
                address_bits=[fixed["minimum"] * address, max(costs) * address],
            )
        output.append(row)
        if corrupt or fixed["minimum"] > 2:
            break
    return {"rows": total, "address": address, "boxes": len(boxes), "records": output}


def run(times, inputs):
    return search(times, 232, 1400000000, (0, 1, 2, 4, 6, 7), True, compare)

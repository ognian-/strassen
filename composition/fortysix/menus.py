"""Replication, one-edge movement, and block-only routing."""

from collections import Counter
from itertools import combinations, product

from ..fortyfive.menus import control, union
from .common import past


def motion(j, split, jobs, core, domain):
    # Each remote delivery occupies an edge. A resident table may serve
    # more than one job. Replay the full table after translation.
    moves = []
    load = Counter()
    for v, z in jobs:
        masks, index, *_ = domain(v)
        w = dict(z)
        assert set(w) == {m ^ v for m in masks}
        packet = sum(w[m ^ v] << index[m] for m in masks)
        assert all((packet >> index[m] & 4095) == w[m ^ v] for m in masks)
    for k in sorted({z for _, z in jobs}):
        goals = [v for v, z in jobs if z == k]
        opts = min(
            (len(q), sum(min((x ^ v).bit_count() for x in q) for v in goals), q)
            for h in range(1, len(core) + 1)
            for q in combinations(core, h)
            if all(min((x ^ v).bit_count() for x in q) <= 1 for v in goals)
        )
        for v in goals:
            x = min(opts[2], key=lambda t: (t ^ v).bit_count())
            if v != x:
                assert (v ^ x).bit_count() == 1
                load[tuple(sorted([x, v]))] += 1
                moves.append([x, v])
    return [j, split, len(jobs), moves, max(load.values(), default=0)]


def codes():
    hist = Counter()
    examples = {}
    for q, c, cap, _, cases in control("codes"):
        for _, n, (words, logs) in cases:
            for i, j, d, f, p in logs:
                rule = dict(p[2])
                if len(set(rule.values())) == 1:
                    continue
                V = [
                    "".join(x for t, x in enumerate(w) if t not in (i, j))
                    for w in words
                ]
                r = p[1]
                widths = {
                    x: (len({v[:r] for v in V if v[r] == x}) + 1) // 2 for x in rule
                }
                # Each symbol can relabel its occupied blocks injectively.
                needs = {
                    t: max(widths[x] for x in rule if rule[x] == t)
                    for t in set(rule.values())
                }
                key = max(widths.values()), sum(needs.values())
                hist[key] += 1
                examples.setdefault(key, [q, c, n, i, j, rule, widths])
    return [[k, v, examples[k]] for k, v in sorted(hist.items())]


def sites():
    # Keep one early destination. Replicate exactly this commitment.
    panels = [s for i, j, ref, s in past(36, "faces") if i in (15, 47) and j == 0]

    def tariff(rows, c, r):
        out = {}
        for mask, base, b, *_ in rows:
            fee = 0 if mask == 15 else c + r if mask.bit_count() in (1, 3) else 2 * c
            out[b, mask] = min(out.get((b, mask), 10**8), 2 * base + fee)
        return out

    F = tariff(panels[0], 6, 6)
    result = []
    for u, v, *_ in control("faces"):
        A, B = [tariff(g, *h) for g, h in zip(panels, (u, v))]
        options = []
        for a, b in product(A, B):
            if a[0] == b[0] or (a[1] ^ b[1]).bit_count() > 1 or b not in F:
                continue
            for copies in [1, 2, 3]:
                if all(any(j != lost for j in range(copies)) for lost in range(copies)):
                    options.append([copies, A[a] + B[b] + F[b], a, b])
                    break
        result.append([u, v, min(options)])
    return result


def run(times, inputs):
    return dict(codes=codes(), faces=sites(), motion=union(times, inputs, motion))

"""Exact finite horizon partitions and deterministic edit layers."""

import json
from functools import cache
from itertools import combinations
from .common import get
from ..twentyfour.fold import distance, intersections, BITS, follow
from ..twentythree.fold import analyze
from itertools import product


def graph(opts, k):
    edits = [z for z in range(512) if z.bit_count() <= k]
    g = [set() for _ in range(512)]
    for i in range(512):
        for j in range(i):
            if all(row[i | z] & row[j | z] for z in edits for row in opts):
                g[i].add(j)
                g[j].add(i)

    def visit(v, p, x):
        if not p and not x:
            yield tuple(sorted(v))
            return
        pivot = max(sorted(p | x), key=lambda i: len(p & g[i]))
        for a in sorted(p - g[pivot]):
            yield from visit(v + [a], p & g[a], x & g[a])
            p.remove(a)
            x.add(a)

    whole = set()
    failed = []
    for group in visit([], set(range(512)), set()):
        if all(all(intersections([x | z for x in group], opts)) for z in edits):
            whole.add(group)
        else:
            failed.append(group)
            for i in range(len(group) - 1, 0, -1):
                for v in combinations(group, i):
                    if all(all(intersections([x | z for x in v], opts)) for z in edits):
                        whole.add(v)
    return (
        sum(map(len, g)) // 2,
        failed,
        sorted([t for t in whole if not any(set(t) < set(u) for u in whole)]),
    )


def cover(groups):
    masks = [sum(1 << x for x in g) for g in groups]
    links = [[i for i, g in enumerate(groups) if x in g] for x in range(512)]
    fixed = sorted({v[0] for v in links if len(v) == 1})
    left = (1 << 512) - 1
    for i in fixed:
        left &= ~masks[i]

    @cache
    def best(mask):
        if not mask:
            return ()
        i = (mask & -mask).bit_length() - 1
        return min(((j, *best(mask & ~masks[j])) for j in links[i]), key=len)

    selected = fixed + list(best(left))
    seen = set()
    items = []
    for j in selected:
        items.append(sorted(set(groups[j]) - seen))
        seen.update(items[-1])
    assert len(seen) == 512 and all(items)
    return items, [len(fixed), left, best.cache_info().currsize]


def build(opts, states, k):
    # The remaining insertion budget is public. Reuse state numbers across layers.
    layers = []
    for d in reversed(range(k + 1)):
        answers = [intersections(t, opts) for t in states]
        assert all(all(a) for a in answers)
        if not d:
            layers.append([states, []])
            break
        edits = [i for i in range(512) if i.bit_count() < d]

        def profile(t):
            return [x for i in edits for x in intersections([u | i for u in t], opts)]

        nxt = []
        labels = []
        transitions = []
        request = sorted(
            {tuple(sorted({x | e for x in g})) for g in states for e in BITS},
            key=lambda t: (-len(t), t),
        )
        table = {}
        for t in request:
            a = profile(t)
            assert all(a)
            for j, b in enumerate(labels):
                if all(u & v for u, v in zip(a, b)):
                    labels[j] = [u & v for u, v in zip(a, b)]
                    nxt[j].update(t)
                    table[t] = j
                    break
            else:
                table[t] = len(nxt)
                labels.append(a)
                nxt.append(set(t))
        for g in states:
            transitions.append([table[tuple(sorted({x | e for x in g}))] for e in BITS])
        layers.append([states, transitions])
        states = list(map(sorted, nxt))
    return layers


def run(times, inputs):
    opts = get("dispatch")["cells"]
    old = get("fold")["complete"]
    counts, ex = distance(opts)
    assert counts[3] == 103 and max(counts) == 3
    assert (
        sum(
            bool(analyze([r])["joint_obstruction"])
            for r in product(range(1, 8), repeat=4)
        )
        == 60
    )
    states = follow(opts, [r[0] for r in old["states"]["groups"]])
    assert json.loads(json.dumps(states["transitions"])) == old["states"]["transitions"]
    result = {}
    for k in (1, 2):
        pairs, failed, groups = graph(opts, k)
        items, lower = cover(groups)
        layers = build(opts, items, k)
        widths = [len(g) for g, t in layers]
        result[k] = dict(
            pairs=pairs,
            failed=failed,
            maximal=groups,
            lower=lower,
            layers=layers,
            widths=widths,
        )
    return dict(pairs=counts, witness=ex, horizon=result)

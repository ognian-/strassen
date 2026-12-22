"""Directed tests on simultaneous price minima and signed implication closure."""

from itertools import product, combinations, permutations
from collections import Counter
from .common import get


def envelope(x):
    cols = {
        s: dict(m)
        for s, m in x["marginals"]
        if any(s == k for r in x["rows"] for k, h in r[3])
    }
    joint = {(i, j): {tuple(z) for z, v in d} for (i, j), d in x["joints"]}
    counts = Counter()
    for vals in product(*cols.values()):
        d = dict(zip(cols, vals))
        if any((d[i], d[j]) not in p for (i, j), p in joint.items()):
            continue
        costs = [0] + [
            -c - sum(dict(m)[d[k]] for k, m in h)
            for i, j, c, h, *_ in x["rows"]
            if i == 1
        ]
        a = tuple(j for j, w in enumerate(costs, 1) if w == min(costs))
        counts[a] += 1
    return sorted(counts.items())


def closure(x):
    edges = x["halfspaces"]["edges"]
    signs = {}
    for i, a, j, b in edges:
        signs.setdefault(i, set()).add(a)
        signs.setdefault(j, set()).add(b)
    # x+y<=0 and -y+z<=0 imply x+z<=0.
    facts = {((i, a), (j, b)) for i, a, j, b in edges}
    facts |= {(b, a) for a, b in facts}
    chains = []
    for a, (j, b) in sorted(facts):
        for (left, d), c in sorted(facts):
            if left == j and b != d and c[0] != a[0]:
                assert (a, c) in facts
                chains.append((a, (j, b), c))
    # Greedy removal of individual tests, retaining an explicit two-edge proof
    # whose dependencies are checked again below.
    keep = set(facts)
    skip = []
    for a, b, c in chains:
        if (a, b) not in keep or (a, c) not in keep:
            continue
        if any(u[0] == b[0] and u != b and v == c for u, v in keep):
            if (a, c) in keep:
                keep.remove((a, c))
                keep.remove((c, a))
                skip.append([a, b, c])
    # Verify transitive closure, as a deleted test may use a later deletion.
    while True:
        extra = {
            (a, c)
            for a, b, c in chains
            if (a, b) in keep
            and any(u[0] == b[0] and u != b and v == c for u, v in keep)
        }
        if extra <= keep:
            break
        keep.update(extra)
    assert keep == facts
    return [len(edges), len(chains), skip]


def run(times, inputs):
    panel = get("stems")
    rows = get("stems", inputs) + get("trace", inputs)["examples"]
    out = {}
    for mode, cases in panel.items():
        labels = envelope(cases[-1])
        assert all(any(tuple(v) == q for q, w in labels) for v, _ in rows)
        directed = []
        for i, j in permutations(range(1, 19), 2):
            witness = next(
                (k for k, (g, q) in enumerate(rows) if i in g and j not in g), None
            )
            possible = any(i in g and j not in g for g, _ in labels)
            assert possible == (witness is not None)
            directed.append([i, j, witness, possible])
        out[mode] = dict(
            bounds=labels, tests=directed, closure=[closure(x) for x in cases]
        )
    masks = set.union(*(set(t[2]) for g, t in rows))
    pairs = [
        (i, j) for i, j in combinations(range(len(rows)), 2) if rows[i][0] != rows[j][0]
    ]
    cover = {}
    for h in sorted(masks):
        key = sum(
            1 << p
            for p, (i, j) in enumerate(pairs)
            if (h in rows[i][1][2]) != (h in rows[j][1][2])
        )
        if key:
            cover.setdefault(key, h)
    for k in range(1, len(rows)):
        for q in combinations(cover, k):
            good = 0
            for z in q:
                good |= z
            if good == (1 << len(pairs)) - 1:
                return dict(modes=out, readings=[cover[z] for z in q])
    raise ValueError()

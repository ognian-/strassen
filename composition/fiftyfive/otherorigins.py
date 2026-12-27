"""One fewer state with all the individually dispensable origins required."""

from collections import Counter
from itertools import combinations
from pathlib import Path

from ..fiftyfour import fibrecost, redirect
from ..fiftyfour.common import past
from ..fiftyfour.fibrecost import BITS, collect, intersections


def minimum(V, missing, C):
    # Include the strongest required arrival for each label.
    T = [0, 2, 256]
    active = {}
    for i, x in enumerate(V):
        if x not in missing or i == 3:
            active[x] = T
        elif i in (1, 2) and V[0] not in missing:
            active[x] = [0, (256 if i == 1 else 2)]
    U = list(active)
    good = []
    for q in range(1, 1 << len(U)):
        vals = [x for i, x in enumerate(U) if q >> i & 1]
        if all(
            all(intersections([x | b for x in vals if b in active[x]], C))
            for b in T
            if any(b in active[x] for x in vals)
        ):
            good.append(q)
    costs = [0]
    for p in range(1, 1 << len(U)):
        costs.append(1 + min(costs[p ^ g] for g in good if p & g == g))
    return costs[-1]


def build(data, C, drops):
    # All full groups use the same local templates. A cross host serves only
    # complementary partial arrivals. It has no initializer.
    G = []
    joint = []
    cross = len(drops) == 2 and all(x & 258 for x in drops)
    for V, P, n, _ in data:
        if n == 1:
            groups = [15]
        if n == 2:
            groups = [g for g, _ in P if g.bit_count() == 2]
        if n == 3:
            groups = [1, 4, 10] if V[2] in drops else [1, 2, 12]
        if n == 4:
            groups = [1, 2, 4, 8]
        assert len(groups) == n
        for g in groups:
            Y = [x for j, x in enumerate(V) if g >> j & 1]
            if any(x in drops for x in Y):
                assert set(Y) <= set(drops)
                if cross:
                    joint.extend(Y)
            else:
                G.append(Y)
    starts = {x: i for i, G0 in enumerate(G) for x in G0}
    H = []
    for i, g in enumerate(G):
        row = []
        z = g[0] | 258
        for b in BITS:
            if b in (2, 256):
                image = {starts.get(x | b, len(G)) for x in g}
                (dest,) = image
            elif z in g:
                dest = starts[z | b]
            else:
                dest = i
            row.append(dest)
        H.append(row)
    if joint:
        row = [len(G)] * len(BITS)
        for x in joint:
            row[BITS.index(x ^ (x | 258))] = starts[x | 258]
        H.append(row)
    assert 512 - len(starts) == len(drops)
    result = collect(H, starts.items(), C)
    assert result[:3] == ([], 0, 128)
    return G, H, result


def run(times, inputs):
    # Rerun historical two-entry repairs, including the depth-five vetoes.
    from .. import fiftyfour

    archive = Path(fiftyfour.__file__).resolve().parents[2] / "artifacts" / "campaign54"
    trial = redirect.run({}, archive)
    assert len(trial) == 6
    repaired = Counter(len(z[3]) for h in trial for z in h["drop"])
    data = fibrecost.run({}, archive)
    assert len(data["safe"]) == 35 and len(data["initial"]) == 128
    C = past(24, "dispatch")["cells"]
    d = data["groups"]
    count = Counter()
    same = []
    for V, P, n, Q in d:
        assert n == minimum(V, [], C)
        allowed = [x for x in V if x not in data["safe"]]
        for x in allowed:
            assert n == minimum(V, [x], C)
        for q in combinations(allowed, 2):
            lo = minimum(V, q, C)
            count[n, lo] += 1
            if lo < n:
                assert lo == n - 1 and (
                    n == 2
                    and V[0] in q
                    and V[3] not in q
                    or n == 4
                    and list(q) == V[1:3]
                )
                same.append(q)
    assert len(same) == 44
    partial = [V for V, _, n, _ in d if n >= 3]
    cross = [
        (a[1], b[2])
        for a in partial
        for b in partial
        if a != b and all(intersections([a[1], b[2]], C))
    ]
    assert len(cross) == 225
    full = build(d, C, [])
    assert len(full[1]) == 249
    verify = Counter()
    examples = []
    for p in [same, cross]:
        for q in p:
            G, H, stats = build(d, C, q)
            assert len(H) == 248
            verify[(len(G), *stats[2:])] += 1
            if q == p[0]:
                examples.append([q, G, H])
    return {
        "safe": data["safe"],
        "old": sorted(repaired.items()),
        "same_summary": sorted(count.items()),
        "within": same,
        "across": cross,
        "checks": sorted(verify.items()),
        "witness": examples,
    }

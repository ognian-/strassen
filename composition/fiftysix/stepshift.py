"""LVI. Augment the moving palettes in the original head conflict graph."""

import json
from collections import Counter
from itertools import combinations
from pathlib import Path

from ..fiftyfive.turnboard import board, certificates


def residual(D, G, T):
    demand = Counter({i: len(t) for i, t in enumerate(T) if G[i] and t})
    k = len(T[0])
    assert k == 32
    n = sum(demand[v] for v in T[0])
    assert n == max(sum(demand[v] for v in group) for group in T) == 704
    old = [int(t, 16) for t in D["two_hex"]]
    groups = [{i for i, a in enumerate(old) if a >> j & 1} for j in range(n)]
    debt = demand - Counter(i for v in groups for i in v)
    assert debt.total() == 28
    return n, demand, groups, debt


def repair(G, groups, debt):
    archive = json.loads(Path(__file__).with_name("_stepshift.json").read_text())
    out = []
    touched = set()
    for stage in archive:
        arity = Counter()
        for tree in stage:
            r = tree[0][0]
            assert debt[r] > 0
            debt[r] -= 1
            buffer = Counter([r])
            used = set()
            for v, j, *removed in tree:
                assert j not in used
                touched.add(j)
                used.add(j)
                assert v not in groups[j] and buffer[v] > 0
                assert sorted(removed) == sorted(x for x in groups[j] if G[v] >> x & 1)
                groups[j].difference_update(removed)
                groups[j].add(v)
                buffer[v] -= 1
                buffer.update(removed)
                arity[len(removed)] += 1
            assert not any(buffer.values())
        out.append([len(stage), sorted(arity.items()), debt.total()])
    return out, len(touched)


def run(times, inputs):
    T, G = board()
    n, demand, groups, debt = residual(certificates(), G, T)
    trace, changed = repair(G, groups, debt)
    assert not debt.total()
    assert demand == Counter(i for v in groups for i in v)
    masks = [0] * 625
    for j, S in enumerate(groups):
        assert all(not G[x] >> y & 1 for x, y in combinations(S, 2))
        for i in S:
            masks[i] |= 1 << j
    sizes = []
    for group in T:
        s = 0
        for x in group:
            assert not s & masks[x]
            s |= masks[x]
        sizes.append(s.bit_count())
    assert max(sizes) == n
    return {
        "moves": trace,
        "changed": changed,
        "tight": [i for i, t in enumerate(sizes) if t == n],
        "price": n,
        "paths": sum(sizes),
        "pairs": sum(demand.values()),
        "multiplicity": sorted(Counter(map(len, groups)).items()),
    }

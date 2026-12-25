"""Which single missing origins save physical states?"""

from collections import Counter
from itertools import combinations

from ..fortyeight.fold import BITS, ORDERS, intersections
from .common import past


def collect(H, origins, cells, cuts=()):
    at = [set() for _ in H]
    seen = set()
    for x, s in origins:
        for letters in ORDERS:
            t, v = s, x
            for b in letters:
                at[t].add(v)
                j = BITS.index(b)
                if (t, j) in cuts:
                    break
                t, v = H[t][j], v | b
            else:
                seen.add((t, v))
    queue = sorted(seen)
    for t, v in queue:
        at[t].add(v)
        for j, b in enumerate(BITS):
            p = H[t][j], v | b
            if (t, j) not in cuts and p not in seen:
                queue.append(p)
                seen.add(p)
    bad = [i for i, G in enumerate(at) if G and not all(intersections(G, cells))]
    return bad, sum(not G for G in at), len(seen), sum(map(len, at))


def fibre(z, C):
    V = [z ^ 258, z ^ 256, z ^ 2, z]

    def feasible(S, T):
        return all(
            all(intersections({x | b for x in S} | {x | b for x in T if b in T[x]}, C))
            for b in (0, 2, 256)
        )

    permitted = []
    for p in range(1, 16):
        S = [x for j, x in enumerate(V) if p >> j & 1]
        if feasible(S, {}):
            aware = 0
            for j, x in enumerate(V):
                if p >> j & 1:
                    continue
                suffix = [(), (0, 256), (0, 2), (0, 2, 256)][j]
                if feasible(S, {x: suffix}):
                    aware |= 1 << j
            permitted.append([p, aware])
    D = [0]
    for v in range(1, 16):
        D.append(1 + min(D[v ^ p] for p, _ in permitted if p & v == p))
    cuts = []
    for j in range(4):
        live = 15 ^ (1 << j)
        after = min(
            [D[live] + 1]
            + [1 + D[live ^ p] for p, w in permitted if w >> j & 1 and p & live == p]
        )
        cuts.append([D[live], after])
    return [V, permitted, D[15], cuts]


def run(times, inputs):
    C = past(24, "dispatch")["cells"]
    M = [x for x in range(512) if x & 258 == 258]
    labels = [b ^ 258 for b in M]
    witnesses = {}
    gaps = Counter()
    for x, y in combinations(M, 2):
        hit = next(
            (m, k)
            for m in sorted(labels, key=lambda b: (b.bit_count(), b))
            for k, F in enumerate(C)
            if not F[x | m] & F[y | m]
        )
        gaps[hit[0].bit_count()] += 1
        witnesses[hit] = [x, y]
    D = [fibre(z, C) for z in M]
    starters = [x for V, _, n, Q in D for x, (a, b) in zip(V, Q) if a < n]
    safe = [x for V, _, n, Q in D for x, (a, b) in zip(V, Q) if b < n]
    assert len(starters) == 128 and len(safe) == 35
    assert safe == [V[0] for V, _, n, _ in D if n >= 3]
    assert sum(v[2] for v in D) == 249
    archived = past(39, "fold")["common"]
    G, H = archived["groups"], archived["table"]
    starts = [next(k for k, g in enumerate(G) if v in g) for v in range(512)]
    assert len(H) == len(set(starts)) == 249
    full = collect(H, enumerate(starts), C)
    assert full[:2] == ([], 0)
    # The 35 are literal singleton states with no incoming transition.
    removed = [starts[v] for v in safe]
    incoming = {t for R in H for t in R}
    assert not incoming.intersection(removed)
    assert all(G[t] == [v] for t, v in zip(removed, safe))
    keep = [j for j in range(len(H)) if j not in removed]
    compact = [[keep.index(x) for x in H[i]] for i in keep]
    other = [(v, keep.index(t)) for v, t in enumerate(starts) if v not in safe]
    reduced = collect(compact, other, C)
    assert len(keep) == 214 and reduced[:2] == ([], 0)
    return {
        "gaps": sorted(gaps.items()),
        "examples": sorted(witnesses.items()),
        "groups": D,
        "initial": starters,
        "safe": safe,
        "old": [full, removed, reduced],
    }

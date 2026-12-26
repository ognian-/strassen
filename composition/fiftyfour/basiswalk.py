"""The seven basis graphs, missing directions and the cost of a labelled release."""

from collections import Counter, defaultdict
from itertools import combinations
from math import prod

from ..fiftythree.lift import decompose, span, src
from ..fortyseven.common import get
from ._rankblocks import blocks, coordinates
from .common import past
from .release import unpack


def distance(V, seeds, pred):
    todo = sorted(seeds)
    dist = {i: 0 for i in seeds}
    for i in todo:
        for j in sorted(V[i]):
            if j not in dist and pred(j, i):
                dist[j] = dist[i] + 1
                todo.append(j)
    return dist


def reach(V, G, price):
    scores = sorted({price[i] for i in G})
    minima = {i for i in G if price[i] == scores[0]}
    shortest = distance(V, minima, lambda x, y: True)
    mono = distance(V, minima, lambda x, y: price[x] >= price[y])
    strict = distance(V, minima, lambda x, y: price[x] > price[y])
    gap = {}
    for c in scores:
        for i in distance(V, minima, lambda x, y, c=c: price[x] <= c):
            gap.setdefault(i, c - price[i])
    return [
        [i, price[i], shortest[i], mono.get(i), strict.get(i), gap[i]]
        for i in sorted(G)
    ]


def release_distance(t):
    # For 15 terms the complement must have nullity at least two.
    x = [a for a, _, _ in t]
    assert len(span(x)) == 7
    for m in range(1, 14):
        W = [
            I for I in combinations(range(13), m) if len(span(x[j] for j in I)) <= m - 2
        ]
        if W:
            return [m, len(W), W[0]]
    raise AssertionError


def run(times, inputs):
    panel = get("release", inputs)
    cases = panel["cases"]
    L = cases[1716:]
    T = past(52, "split")["types"]
    K = {tuple(sorted(map(tuple, t))): i for i, (_, _, t, _) in enumerate(T)}
    V = [set() for i in K]
    ars = defaultdict(set)
    edges = []
    parts = []
    size = []
    data = {}
    for i, (tag, _, t, _) in enumerate(T):
        R = coordinates(t)
        if tag not in data:
            ones = [q for q in R if len(decompose(q)) == 1]
            data[tag] = ones
            C = {R[q]: decompose(q)[0] for q in ones}
            N = [(len(B[0]), len(B)) for B in blocks(C, [x for x, y, z in t])]
            parts.append([tag, N])
            assert prod(n for r, n in N) == sum(1 for g, *_ in T if g == tag)
        for q in data[tag]:
            h = R[q]
            if h.bit_count() < 2:
                continue
            for j in range(13):
                if not h >> j & 1:
                    continue
                u = t[j][0]
                key = tuple(
                    sorted(
                        [
                            (x ^ (u * (h >> k & 1)), y, z)
                            for k, (x, y, z) in enumerate(t)
                            if k != j
                        ]
                        + [(u, *decompose(q)[0])]
                    )
                )
                k = K[key]
                assert T[k][0] == tag
                ars[i, j].add(k)
                edges.append((i, j, h, k))
                V[i].add(k)
        size.append(release_distance(t))
    assert len(edges) == sum(map(len, V)) == 894
    assert all(i in V[j] for i, U in enumerate(V) for j in U)
    group = []
    history = []
    for tag in range(7):
        G = {j for j, (g, *_) in enumerate(T) if tag == g}
        distances = Counter()
        bases = {i: {(a, b) for x, a, b in T[i][2]} for i in G}
        for i in G:
            D = distance(V, [i], lambda x, y: True)
            assert D.keys() == G
            assert all(D[j] == len(bases[i] - bases[j]) for j in G)
            distances.update(D.values())
        group.append(
            [tag, len(G), sum(len(V[j]) for j in G) // 2, sorted(distances.items())]
        )
        history.append([reach(V, G, [x[c] for x in L]) for c in [4, 5, 6]])
    fast = Counter()
    for i in range(132):
        for j in range(13):
            rows = {i} | ars[i, j]
            entry = cases[13 * i + j]
            assert [min(L[x][k] for x in rows) for k in range(4, 7)] == entry[4:7]
            fast[len(rows), bool(entry[3])] += 1
    # Incidence with the entire old catalogue is checked at the level
    # of unordered arrays inside the release computation.
    assert all(
        (u and a == 13 and not b) or (not u and not a and b)
        for a, u, b, _ in panel["unique"]
    )
    best = []
    for idx, _, prices, _ in panel["global"]:
        terms = unpack(next(x[4:] for x in panel["supports"] if x[0] == idx))
        original = tuple(sorted((x & ~16, y, z) for x, y, z in terms if x != 16))
        i = K[original]
        assert src.tensor(original) == src.tensor(T[i][2])
        best.append([idx, i, prices])
    assert {q[0] for q in size} == {5}
    return {
        "components": parts,
        "edges": edges,
        "groups": group,
        "prices": history,
        "direct": sorted(fast.items()),
        "distance": size,
        "global": best,
    }

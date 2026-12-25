"""Recompute both colouring charges for all roots and insertion pairs."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, permutations

from ..fortythree.harmonics import coloring, signals
from .common import cover, old, past


def analyze(g, *_):
    roots = past(47, "harmonics")
    indexed = defaultdict(list)
    for x, i, j in g:
        indexed[i, j].append(x)
    edges = sorted(indexed)
    labels = sorted({x for x, i, j in g})
    edge_masks = [
        sum(1 << j for j, x in enumerate(labels) if x in xs)
        for e in edges
        if (xs := indexed[e])
    ]

    @cache
    def cost(mask):
        return coloring(tuple(e for j, e in enumerate(edges) if mask >> j & 1))[0]

    @cache
    def bill(v):
        return cost(sum(1 << j for j, b in enumerate(edge_masks) if v & b))

    columns = [
        sum(1 << j for j, x in enumerate(labels) if x >> a & 1) for a in range(64)
    ]
    legal = defaultdict(dict)
    for j, (A, B, R, t, extra, _) in enumerate(roots):
        c = sum(
            1 << i
            for i, x in enumerate(labels)
            if ((x & R).bit_count() ^ (x & A == A) ^ (x & B == B)) & 1
        )
        orig = [k for k in range(64) if t >> k & 1]
        assert len(orig) == 3
        for remaining in orig:
            d = tuple(k for k in orig if k != remaining)
            for i, k in combinations(extra, 2):
                v = c ^ columns[remaining] ^ columns[i] ^ columns[k]
                a, b = bill(v), bill(~v)
                if max(a, b) <= 14:
                    legal[i, k].setdefault(j, {})[d] = (a, b)
    hist = Counter()
    examples = {}
    index = []
    prices = Counter()
    winners = {}
    for p, D in sorted(legal.items()):
        if len(D) < len(roots):
            continue
        L = [set(D[j]) for j in range(len(roots))]
        common = cover(L)
        dates = []
        menus = []
        for j, t in enumerate(L):
            a = 7 if j % 2 == 0 else 40
            dates.append({sum(d) - a for d in t if a in d})
        for a in range(2):
            rows = dates[a::2]
            menus.append(cover(rows))
        # A decoding branch may use a different calendar from its sibling.
        charge = []
        for i in [33, 34, 36]:
            group = [j for j, R in enumerate(dates) if i in R]
            assert len(group) == 4 and all(dates[j] == {i, i + 8} for j in group)
            for a, x in enumerate((7, 40)):
                G = [j for j in group if j % 2 == a]
                charge.append(
                    [
                        max(max(D[j][tuple(sorted((x, y)))]) for j in G)
                        for y in (i, i + 8)
                    ]
                )
        policy = (
            max(map(min, charge)),
            max(map(max, charge)),
            max(
                min(max(a, b) for a, b in zip(u, v))
                for u, v in zip(charge[::2], charge[1::2])
            ),
            max(max(D[j][tuple(sorted(R))]) for j, R in enumerate(dates)),
        )
        prices[policy] += 1
        winners.setdefault(policy, [p, charge])
        key = tuple(tuple(sorted(d)) for d in L)
        if key not in examples:
            examples[key] = [
                p,
                len(common),
                common,
                menus,
                [[[d, *v] for d, v in sorted(D[j].items())] for j in range(len(D))],
            ]
        hist[key] += 1
        index.append([p, list(hist).index(key)])
    assert [list(p) for p, _ in index] == old("harmonics")["uniform"]
    assert cost.cache_info().currsize == old("harmonics")["graphs"]
    erasures = Counter()
    for words in permutations(range(4), 3):
        ambiguous = []
        for bit in (1, 2):
            for x in (0, bit):
                G = {i for i, w in enumerate(words) if w & bit == x}
                if len(G) > 1:
                    ambiguous.append(G)
        assert len(ambiguous) == 2
        backup = cover(ambiguous)
        erasures[len(backup), max(map(len, ambiguous)), backup] += 1
    return {
        "graphs": cost.cache_info().currsize,
        "patterns": [[hist[k], *examples[k]] for k in hist],
        "index": index,
        "erasures": sorted(erasures.items()),
        "prices": [[k, n, *winners[k]] for k, n in sorted(prices.items())],
    }


def run(times, inputs):
    return signals(analyze)

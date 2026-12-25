"""Read primitive histograms by aggregate parity offsets on paid orders.

The strings below are certificates. Each hexadecimal digit names the left
position of an adjacent transposition in the CURRENT order. Batches of p
swaps (except for a possible shorter last batch) give the paid checkpoints.
"""

from collections import Counter
from itertools import combinations
from math import comb, prod

from .. import planar_pilot as planar
from . import centers, codes, cycles, inverse

ROUTES = {
    1: "",
    2: "",
    3: "32",
    4: "4532641305",
    5: "0714364352104378652473104315426347532",
    6: (
        "59a0726418597894565368145a230179a6856451236725a349081547652934102"
        "532657a6478539768454370581695a804251964857345692701235a641925"
    ),
}


def physical(p):
    """Use one actual positive start for each parity word, in chronological order."""
    h = 2 * p
    offsets = {}
    for x in range(1, 2**h + 1):
        trace = centers.timeline(x, h)
        w = trace["word"]
        if w.count("1") == p:
            mask = int(w[::-1], 2)
            offset = 2**h * trace["states"][-1] - 3**p * x
            assert offset == centers.affine(w)[2] and mask not in offsets
            offsets[mask] = offset
    assert len(offsets) == comb(h, p)
    return offsets


def orbit(order, offsets, basis):
    p = len(order) // 2
    table = []
    for j in range(len(order)):
        read = order[j:] + order[:j]
        address = sum(1 << i for i in read[p:])
        # Renaming the six (or 2p) columns changes which positive starts carry
        # each coefficient. No assumption of trajectory equivariance is used.
        values = {
            u: offsets[sum(((u >> k) & 1) << i for i, k in enumerate(read))]
            for u in offsets
        }
        live = [sum(v * values[u] for u, v in z.items()) for z in basis]
        row = [z.get(address, 0) for z in basis]
        assert live == [4 ** (p - 1) * v for v in row]
        table.append(row)
    assert table[p:] == [[(-1) ** p * v for v in r] for r in table[:p]]
    return table


def route(p):
    order = list(range(2 * p))
    offsets = physical(p)
    basis = []
    for tree in planar.trees(p):
        m = planar.matching(planar.dyck(tree))
        basis.append(cycles.products(tuple((i, j) for i, j in enumerate(m) if i < j)))
    moves = [int(j, 16) for j in ROUTES[p]]
    d = len(basis)
    assert len(moves) == d - p
    samples = []
    rows = []
    previous = None
    for pos in range(0, d, p):
        batch = moves[max(pos - p, 0) : pos] if pos else []
        # The last incomplete batch may have fewer than p moves.
        indices = sorted((i + 1) % p for i in batch) if pos else list(range(p))
        assert len(indices) == len(set(indices))
        for i in batch:
            assert 0 <= i < 2 * p - 1
            order[i], order[i + 1] = order[i + 1], order[i]
        table = orbit(order, offsets, basis)
        if previous is not None:
            assert indices == [j for j in range(p) if previous[j] != table[j]]
        else:
            assert all(sum(abs(x) for x in r) == 1 for r in table[:p])
        rows.extend(table[j] for j in indices)
        previous = table
        samples.append({"swaps": batch, "order": order.copy(), "roots": indices})
    assert len(rows) == d and len(samples) == (d + p - 1) // p
    det = planar.bareiss(rows)
    assert abs(det) == 1
    return {
        "p": p,
        "dimension": d,
        "scale": 4 ** (p - 1),
        "swaps": len(moves),
        "det": det,
        "checkpoints": len(samples),
        "samples": samples,
    }


def blind():
    z = cycles.products(((0, 1), (2, 3), (4, 5)))
    assert not cycles.lower(z)
    offsets = physical(3)
    orders = [list(range(6)), [0, 1, 2, 4, 3, 5]]
    answers = [[16 * row[0] for row in orbit(o, offsets, [z])] for o in orders]
    assert answers == [[0] * 6, [0, 16, 0, 0, -16, 0]]
    _, _, graph = codes.channel(codes.PILOT)
    identity = {u: u for u in codes.MESSAGES}
    sets = list(codes.independent(graph))
    wins = {}
    for sgn in (-1, 1):
        weights = {u: 4 + sgn * 3 * z.get(u, 0) for u in codes.MESSAGES}
        assert sum(weights.values()) == 80 and min(weights.values()) == 1
        score, short = max((sum(weights[u] for u in s), sorted(s)) for s in sets)
        assert score == 44 and codes.proper_tail(graph, identity, set(short))
        wins[sgn] = short
    return {
        "positive": sorted(u for u, x in z.items() if x == 1),
        "negative": sorted(u for u, x in z.items() if x == -1),
        "mass": 80,
        "signed_offsets": answers,
        "orders": orders,
        "short": wins,
        "best": 116,
        "common": 120,
    }


def tied():
    """Five active codes. Each four-query branch has two indistinguishable laws."""
    _, _, graph = codes.channel(codes.PILOT)
    identity = {u: u for u in codes.MESSAGES}
    # All pairs are oriented smaller first here, as in the six-label figure.
    pairs = ["012345", "012534", "031245", "051234", "051423"]

    def row(u):
        return [
            prod(
                ((u >> int(i)) & 1) - ((u >> int(j)) & 1)
                for i, j in zip(seq[::2], seq[1::2])
            )
            for seq in pairs
        ]

    rows = {u: row(u) for u in codes.MESSAGES}

    def pairing(x, y):
        return sum(a * b for a, b in zip(x, y, strict=True))

    weights = {u: 5 + pairing(r, [0, 3, 1, 2, 2]) for u, r in rows.items()}
    assert min(weights.values()) == 1 and sum(weights.values()) == 100
    assert not cycles.lower({u: v - 5 for u, v in weights.items()})
    cover = [
        (6, 13, 28, 44),
        (4, 19, 35, 50),
        (2, 7, 14),
        (5, 7, 37),
        (5, 11, 42),
        (1, 21, 37),
        (3, 22, 38),
        (5, 22, 52),
        (7, 25, 41),
        (4, 26, 42),
        (8, 49, 56),
    ]
    assert sum(c[0] for c in cover) == 50
    for _, *clique in cover:
        assert all(i in graph[j] for i, j in combinations(clique, 2))
    assert all(sum(c[0] for c in cover if u in c[1:]) >= w for u, w in weights.items())
    short = [
        [11, 14, 25, 26, 28, 35, 37, 38, 49, 52],
        [7, 11, 13, 21, 22, 25, 26, 35, 49],
        [7, 11, 21, 22, 25, 26, 35, 44, 49],
        [11, 14, 22, 25, 26, 28, 35, 37, 49],
        [14, 25, 28, 35, 37, 38, 42, 49, 52],
    ]
    for s in short:
        assert len(set(s)) == len(s) and codes.proper_tail(graph, identity, set(s))
        assert sum(weights[i] for i in s) == 50
    slopes = [[sum(rows[u][j] for u in s) for j in range(5)] for s in short]
    assert slopes[0] == [0] * 5
    minor = planar.bareiss([r[:4] for r in slopes[1:]])
    normal = [2, 2, 2, 2, 1]
    assert minor == -10 and not any(pairing(r, normal) for r in slopes)
    assert {abs(pairing(r, normal)) for r in rows.values()} == {0, 1, 2}

    # Anchor at label 5. Enumerate alternating traversals on K_5 by
    # their signed edge support. Each sign choice gives a 200-name law.
    edges = [32 + (1 << i) + (1 << j) for i, j in combinations(range(5), 2)]
    moves = []
    for size in (4, 6):
        for support in combinations(edges, size):
            for rest in combinations(support[1:], size // 2 - 1):
                positive = {support[0], *rest}
                step = {u: (1 if u in positive else -1) for u in support}
                step.update({63 - u: -step[u] for u in support})
                if cycles.lower(step):
                    continue
                assert all(2 * w > abs(step.get(u, 0)) for u, w in weights.items())
                slopes_at_step = [sum(step.get(u, 0) for u in s) for s in short]
                assert min(slopes_at_step) < max(slopes_at_step)
                moves.append(sorted(step))
    assert len(moves) == len(set(map(tuple, moves))) == 30
    counts = Counter(
        sum(all(u not in s for u in q) for s in moves) for q in combinations(edges, 4)
    )
    assert counts == {1: 195, 3: 15}
    return {
        "masks": codes.MESSAGES,
        "weights": list(weights.values()),
        "clique_cover": cover,
        "short": short,
        "matching_order": pairs,
        "slopes": slopes,
        "minor": minor,
        "normal": normal,
        "supports": len(moves),
        "four_queries": counts,
        "population": 200,
        "laws": 1 + 2 * len(moves),
    }


def run():
    routes = [route(p) for p in ROUTES]
    solved = inverse.run(routes)
    return {
        "routes": routes,
        "blind": blind(),
        "tied": tied(),
        "inverse": solved,
        "ballot": inverse.ballot(solved),
    }

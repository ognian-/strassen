from .common import past


def train(mode):
    edges = past(32, "stems")[mode][-1]["halfspaces"]["edges"]
    vertices = sorted({x for a, b, c, d in edges for x in [a, c]})
    signs = set(map(tuple, edges)) | {(j, b, i, a) for i, a, j, b in edges}
    labels = {a for i, a, j, b in signs}
    via = [
        [
            v
            for v in vertices
            if any(
                (i, a, v, c) in signs and (v, d, j, b) in signs
                for c in labels
                for d in labels
                if c != d
            )
        ]
        for i, a, j, b in edges
    ]
    chains = [
        (i, a, v, c, d, j, b)
        for i, a, v, c in sorted(signs)
        for k, d, j, b in sorted(signs)
        if i != j and v == k and c != d
    ]
    assert all((i, a, j, b) in signs for i, a, v, c, d, j, b in chains)
    # Any simple chain can contract the last two edges. Verify
    # every three-edge contraction and retain the labelled middle.
    longer = [
        (i, a, v, c, d, j, b, s, u, h)
        for i, a, v, c, d, j, b in chains
        for k, s, u, h in sorted(signs)
        if j == k and b != s and u not in (v, i)
    ]
    assert all(
        (i, a, u, h) in signs and (v, d, u, h) in signs
        for i, a, v, c, d, j, b, s, u, h in longer
    )
    from ..thirtyseven.common import get

    masks = [sum(1 << j for j, t in enumerate(via) if v in t) for v in vertices]
    lost = [
        sum(1 << j for j, (a, x, b, y) in enumerate(edges) if v in (a, b))
        for v in vertices
    ]
    old = get("sites")[mode]
    target = len(old[1])
    out = []
    # Each helper needs both orientations to witness a chain.
    active = [i for i, m in enumerate(masks) if m]
    orient = [sorted({a for i, a, _, _ in signs if i == v}) for v in vertices]
    from collections import Counter

    assert all(len(orient[i]) == 2 for i in active)
    types = Counter()
    for i in active:
        types[tuple(orient[i])] += 1
    from itertools import combinations

    for size in range(1, len(active) + 1):
        solutions = []
        for t in combinations(active, size):
            pos = neg = 0
            for i in t:
                pos |= masks[i]
                neg |= lost[i]
            if (pos & ~neg).bit_count() == target:
                solutions.append(
                    [
                        [vertices[i] for i in t],
                        [size, *[sum(a in orient[i] for i in t) for a in (1, 2, 4, 8)]],
                    ]
                )
        out.append([size, solutions])
    assert next(n for n, v in out if v) == len(old[0])
    return dict(types=sorted(types.items()), target=target, solutions=out)


def run(times, inputs):
    return {k: train(k) for k in past(32, "stems")}

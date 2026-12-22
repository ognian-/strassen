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
    cost = [1 + len({a for i, a, j, b in signs if i == v}) for v in vertices]
    from .common import get

    masks = [sum(1 << j for j, t in enumerate(via) if v in t) for v in vertices]
    lost = [
        sum(1 << j for j, (a, x, b, y) in enumerate(edges) if v in (a, b))
        for v in vertices
    ]
    old = get("sites")[mode]
    target = len(old[1])
    out = []
    for rate in [1, 2]:
        prices = [1 + (v - 1) * rate for v in cost]
        allowed = sum(prices[vertices.index(i)] for i in old[0])
        trials = {}

        def visit(j, p, plus, minus, path):
            z = (plus & ~minus).bit_count()
            t = trials.setdefault(p, [0, 0, []])
            t[0] += 1
            if z > t[1]:
                t[1:] = [z, path]
            for i in range(j, len(vertices)):
                if p + prices[i] <= allowed and masks[i] & ~(minus | plus):
                    visit(
                        i + 1,
                        p + prices[i],
                        plus | masks[i],
                        minus | lost[i],
                        path + [vertices[i]],
                    )

        visit(0, 0, 0, 0, [])
        assert max(t[1] for t in trials.values()) == target
        out.append(
            [
                rate,
                sorted(trials.items()),
                min(k for k, t in trials.items() if t[1] == target),
            ]
        )
    return out


def run(times, inputs):
    return {k: train(k) for k in past(32, "stems")}

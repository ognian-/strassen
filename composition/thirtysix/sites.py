from .common import past


def train(mode):
    import highspy as hi
    import numpy as np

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
    weight = sum(cost) + 1
    n = len(vertices)
    h = hi.Highs()
    h.setOptionValue("output_flag", False)
    h.setOptionValue("threads", 1)
    h.setOptionValue("mip_rel_gap", 0.0)
    N = n + len(edges)
    h.addVars(N, np.zeros(N), np.ones(N))
    h.changeColsCost(N, np.arange(N), np.array(cost + [-weight] * len(edges)))
    h.changeColsIntegrality(n, np.arange(n), np.ones(n, dtype=np.uint8))
    for k, ((i, a, j, b), path) in enumerate(zip(edges, via), n):
        for v in [i, j]:
            h.addRow(0, 1, 2, [k, vertices.index(v)], [1.0, 1.0])
        h.addRow(
            -hi.kHighsInf,
            0,
            len(path) + 1,
            [k] + list(map(vertices.index, path)),
            [1] + [-1] * len(path),
        )
    h.run()
    assert h.getModelStatus() == hi.HighsModelStatus.kOptimal
    S = [v for v, x in zip(vertices, h.getSolution().col_value) if x > 0.5]
    P = [
        [e, min(set(t) & set(S))]
        for e, t in zip(edges, via)
        if e[0] not in S and e[2] not in S and set(t) & set(S)
    ]
    paid = sum(cost[vertices.index(j)] for j in S)
    assert paid - weight * len(P) == round(h.getObjectiveValue())
    return [
        S,
        P,
        len(edges),
        n,
        paid,
        len(chains),
        len(longer),
        list(zip(vertices, cost)),
    ]


def run(times, inputs):
    return {k: train(k) for k in past(32, "stems")}

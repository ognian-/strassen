"""One query per clade. Exact all-ties reader on the disjoint packings."""

from .common import get, past
from collections import defaultdict


def cover(q=None):
    if q is None:
        q = get("readers")["readers"]
    rows = [(i, set(v[:-1])) for i, (f, g) in enumerate(q["packs"]) for p, v in g]
    probes = defaultdict(list)
    for i, (_, g) in enumerate(rows):
        for x in sorted(g):
            probes[x].append(i)
    private = [
        next(x for x in sorted(g) if probes[x] == [i]) for i, (_, g) in enumerate(rows)
    ]
    out = []
    for keep in range(3):
        a, b = [
            {i for i, (j, g) in enumerate(rows) if j == c}
            for c in range(3)
            if c != keep
        ]
        paired = {}

        def augment(i, seen):
            for x in sorted(rows[i][1]):
                for j in probes[x]:
                    if j in b and j not in seen:
                        seen.add(j)
                        if j not in paired or augment(paired[j][0], seen):
                            paired[j] = i, x
                            return True
            return False

        for i in sorted(a):
            augment(i, set())
        # Konig dual via alternating reachability.
        U = a - {i for i, x in paired.values()}
        V = set()
        while True:
            v = {j for i in U for x in rows[i][1] for j in probes[x] if j in b}
            if v == V:
                break
            V = v
            U.update(paired[j][0] for j in V)
        dual = a - U | V
        assert len(dual) == len(paired) and all(
            len((a | b).intersection(g) - dual) <= 1 for g in probes.values()
        )
        plan = [x for i, x in paired.values()] + [
            private[i]
            for i in sorted((U | b) - set(paired) - {j for j, x in paired.values()})
        ]
        assert len(plan) == len(a | b) - len(dual)
        tests = []
        for i, (j, g) in enumerate(rows):
            for step, x in enumerate(plan, 1):
                if x in g:
                    q2 = [
                        z for z in probes[x] if not set(plan[: step - 1]) & rows[z][1]
                    ]
                    for z in q2[:-1]:
                        step += 1
                        if private[z] in g:
                            break
                    else:
                        z = q2[-1]
                    assert rows[z][0] == j
                    tests.append(step)
                    break
            else:
                assert j == keep
                tests.append(len(plan))
        out.append([keep, len(plan), max(tests), plan, sorted(dual)])
    return dict(results=out, private=private)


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
    n = len(vertices)
    h = hi.Highs()
    h.setOptionValue("output_flag", False)
    h.setOptionValue("threads", 1)
    h.setOptionValue("mip_rel_gap", 0.0)
    N = n + len(edges)
    h.addVars(N, np.zeros(N), np.ones(N))
    h.changeColsCost(N, np.arange(N), np.array([1] * n + [-n - 1] * len(edges)))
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
    assert len(S) - (n + 1) * len(P) == round(h.getObjectiveValue())
    return [S, P, len(edges), n]


def run(times, inputs):
    return dict(readers=cover(), sites={k: train(k) for k in past(32, "stems")})

"""Certificate for the sharp two-list threshold at two odd primes.

Use an actual oriented polygonal decomposition. Test the integer free
part by determinants and the additional binary class by all pairs of
projective lines. Traverse all colour splits in the stated interval.
"""

from collections import Counter, defaultdict

import numpy as np

from .fano import det, plane
from .norms import colors
from .socle import rank


def mesh(t):
    edges = {
        **{f"a{i}": (i, 0) for i in range(1, t + 1)},
        **{f"b{i}": (i, 1 + i % 4 if i <= 4 else i - 1) for i in range(1, t + 1)},
        **{f"z{i}": (i, i - 2) for i in range(3, t + 1)},
    }
    faces = [(0, 1, 3, 4, 2), (0, 1, 4), (1, 3, 2), (3, 4, 0), (4, 2, 1), (2, 0, 3)]
    for i in range(5, t + 1):
        old = next(f for f in faces if set(f) == {0, i - 2, i - 1})
        faces.remove(old)
        faces.extend((u, v, i) for u, v in zip(old, old[1:] + old[:1]))
    assert len(edges) == 3 * t - 2 and len(faces) == 2 * t - 2
    assert (t + 1) - len(edges) + len(faces) == 1
    sides = defaultdict(list)
    by_vertices = {frozenset(e): k for k, e in edges.items()}
    for j, f in enumerate(faces):
        for u, v in zip(f, f[1:] + f[:1]):
            k = by_vertices[frozenset((u, v))]
            sides[k].append((j, 1 if (u, v) == edges[k] else -1))
    assert set(sides) == set(edges) and all(
        len(x) == 2 and x[0][0] != x[1][0] for x in sides.values()
    )

    # Quotient coordinates consist of the free differences plus one binary bit.
    def code(k):
        a, b = edges[k]
        return [int(a == i) - int(b == i) for i in range(1, t + 1)] + [
            int(k in {"b1", "z3", "z4"})
        ]

    codes = {k: code(k) for k in edges}
    a = np.array([[dict(sides[k]).get(j, 0) for j in range(len(faces))] for k in edges])
    b = np.array([codes[k] for k in edges])
    c = a.T @ b
    assert not c[:, :t].any() and not (c[:, t] % 2).any()
    assert rank(a, 2) == len(faces) - 1 and rank(a, 3) == len(faces)
    assert rank(b, 2) == t + 1
    assert (
        abs(det([row for k, row in zip(edges, a.tolist()) if not k.startswith("a")]))
        == 2
    )
    return edges, faces, sides, codes


def first(p):
    pts, lines = plane(p)
    center = pts.index((0, 0, 1))
    pencil = [set(s) - {center} for s in lines if center in s]
    rest = [set(s) for s in lines if center not in s]
    labels = [None] * len(pts)
    labels[center] = [f"z{i}" for i in range(3, p + 2)]
    alive = rest.copy()
    for i, s in enumerate(pencil, 1):
        if p == 3 or i > 4:
            choose_b = s - rest[0]
        else:
            n = Counter(x for line in alive for x in line)
            choose_b = set(sorted(s, key=lambda x: (n[x], x))[:2])
        for x in s:
            labels[x] = [("b" if x in choose_b else "a") + str(i)]
        alive = [line for line in alive if line & choose_b]
        if i == 4:
            assert not alive
    return labels, lines


def second(t, q):
    cycle = ["a1", "z3", "b3", "z4", "a2"]
    a = [f"a{i}" for i in range(5, t + 1)]
    trees = [[x for x in cycle if x != d] + a for d in ["z3", "z4", "a1", "a2"]]
    trees += [["a1", "b1", "b3", x] + a for x in ["a3", "a4"]]
    if t > 4:
        trees.extend(
            [trees[0].copy(), trees[0][:4] + [f"z{i}" for i in range(5, t + 1)]]
        )
    while len(trees) < q + 1:
        trees.extend([trees[0].copy(), trees[0].copy()])
    assert len(trees) == q + 1
    return trees


def tune(t, d, labels, trees):
    """Make one of the colour splits. Check it from the changed graph later."""

    def exchange(tree, u, v):
        row = trees[tree]
        row[row.index(u)] = v

    def move(i):
        old = f"b{i}"
        assert labels.count([old]) >= 2
        labels[labels.index([old])] = [f"a{i}"]

    def base():
        move(1)
        exchange(5, "a4", "z4")

    if not d:
        return
    if t == 4:
        if d == 1:
            base()
        else:
            assert d == 2
            move(1)
            move(2)
            exchange(4, "b3", "z4")
        return
    if t == 6 and d == 3:
        base()
        d -= 1
    i = t - d + 1
    assert 5 <= i <= t
    exchange(0, f"a{i}", f"z{i}")
    if i == 5:
        # The edge 43 is b3 reversed. b4 connects 4 to 1.
        move(3)
        exchange(4, "a3", "a4")
    else:
        move(i - 1)


def check(p, q, d):
    assert 3 <= p < q
    t = p + 1
    assert 0 <= d <= t // 2
    edges, faces, sides, codes = mesh(t)
    labels, lines = first(p)
    trees = second(t, q)
    tune(t, d, labels, trees)
    b = p * p + p + 1 + t * (q + 1) + p - 2
    length = Counter(x for row in labels + trees for x in row)
    assert length.total() == b and set(length) == set(edges)
    rows = []
    for k, n in length.items():
        (i, u), (j, v) = sides[k]
        for l in range(n):
            first_vertex = (k, l) if l else i
            last_vertex = (k, l + 1) if l + 1 < n else j
            rows.append(
                (
                    0,
                    0,
                    {
                        first_vertex: u if not l else -1,
                        last_vertex: v if l + 1 == n else 1,
                    },
                )
            )
    slots = colors(rows)
    assert slots == [b // 2 - t + d, b // 2 - d]
    support = [sorted({k for x in line for k in labels[x]}) for line in lines]
    for s in support + trees:
        assert len(s) == t and abs(det([codes[k][:t] for k in s])) == 1
    # Characteristic two requires one extra direction. Solve potentials
    # along each q-tree, then test all restrictions on the p-side.
    signatures = Counter()
    for tree in trees:
        values = {0: 0}
        while len(values) < t + 1:
            n = len(values)
            for k in tree:
                i, j = edges[k]
                if i not in values and j not in values:
                    continue
                if i not in values:
                    i, j = j, i
                z = values[i] ^ codes[k][-1]
                assert values.setdefault(j, z) == z
            assert len(values) > n
        key = "".join(str(values[i]) for i in range(1, 5))
        assert key in ("0011", "0100")
        signatures[key] += 1
        for line in support:
            assert any(
                values[edges[k][0]] ^ values[edges[k][1]] ^ codes[k][-1] for k in line
            )
    return {
        "p": p,
        "q": q,
        "faces": len(faces),
        "paths": len(edges),
        "rows": b,
        "slots": slots,
        "odd_paths": sum(x % 2 for x in length.values()),
        "lines": len(support),
        "binary_pairs": len(support) * len(trees),
        "signatures": dict(signatures),
        "incidence_minor": 2,
        "excess": t,
    }


def run():
    return {
        "cases": [
            check(p, q, d)
            for p, q in [(3, 5), (3, 7), (5, 7), (7, 11), (11, 13), (13, 17)]
            for d in range((p + 1) // 2 + 1)
        ],
        "obstruction_margin": [
            {
                "p": p,
                "slack": e,
                "forest": f,
                "weak_margin": (p - 1) * (p - e + f) - 2 * (p + 1) - 4 * f,
            }
            for p in (5, 7, 11)
            for e in (0, p - 3)
            for f in (0, 1, 10)
        ],
    }

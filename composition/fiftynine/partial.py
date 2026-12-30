"""Vary the output subspace of a two-row multiplication without moving the inputs."""

from collections import Counter
from itertools import combinations, product

from ..fiftyeight.exterior import Basis, installed, outer, sub


def coordinate(pattern):
    """Bit i of a column requests row i. Indices of B are column-major here."""
    goals = {
        (i, j): {(2 * i + u) * 2 * len(pattern) + 2 * j + u: 1 for u in range(2)}
        for i in range(2)
        for j, p in enumerate(pattern)
        if p >> i & 1
    }
    residual = {j: dict(v) for j, v in goals.items()}
    y = []
    e = [j for j, p in enumerate(pattern) if p == 3]
    for k in range(0, len(e) - 1, 2):
        for a, b, c in installed():
            left = {(i - 1) * 2 + j - 1: t for (i, j), t in a.items()}
            right = {e[k + j - 1] * 2 + i - 1: t for (i, j), t in b.items()}
            term = outer(left, right, 2 * len(pattern))
            y.append(term)
            for (i, j), t in c.items():
                sub(residual[i - 1, e[k + j - 1]], term, t)
    for (i, j), v in residual.items():
        if v:
            assert v == goals[i, j]
            y.extend({k: w} for k, w in v.items())
    assert Basis().include(y) == Basis().include(y + list(goals.values())) == len(y)
    return len(y)


def determinant(x):
    return x[0] * x[3] - x[1] * x[2]


def plane(a, b):
    # The span of requested matrices is also the plane of output weights.
    keys = [{i: t for i, t in enumerate(row)} for row in (a, b)]
    if Basis().include(keys) < 2:
        return None
    h = Basis().include(
        [dict(enumerate(t)) for row in (a, b) for t in (row[:2], row[2:])]
    )
    x = determinant(a)
    z = determinant(b)
    y = determinant([s + t for s, t in zip(a, b, strict=True)]) - x - z
    d = y * y - 4 * x * z
    if not (x or y or z):
        tag = "pencil"
    else:
        tag = "two" if d > 0 else "double" if not d else "none"
    return h, tag, 4 if tag in ("pencil", "two") else 6


def pencils():
    rows = list(product((-1, 0, 1), repeat=4))
    hist = Counter()
    for a, b in combinations(rows, 2):
        t = plane(a, b)
        if t:
            hist[t] += 1
    # In each nonsplit example three rank-one matrices span the requested
    # two-space. Two copies of the decomposition give all coefficients.
    I = (1, 0, 0, 1)
    J = (0, -1, 1, 0)
    N = (0, 1, 0, 0)
    left = (1, 0, 0, 0)
    right = (0, 0, 0, 1)
    examples = []
    for b, ext, charge in ((J, (1, -1, 1, -1), 6), (N, N, 6), (left, None, 4)):
        items = [left, right] + ([ext] if ext else [])
        assert all(not determinant(x) for x in items)
        vectors = [dict(enumerate(v)) for v in [*items, I, b]]
        assert Basis().include(vectors) == len(items)
        assert plane(I, b)[2] == charge == 2 * len(items)
        examples.append({"requested": [I, b], "rank_one": items, "cost": charge})
    return {"pairs": [[*k, v] for k, v in sorted(hist.items())], "examples": examples}


def run(times, inputs):
    hist = Counter()
    controls = []
    for h in range(1, 9):
        for r in range(1, 2 * h + 1):
            bound = max(2 * h, r + (r + h + 1) // 2)
            if h <= 2 * r:
                controls.append([h, r, bound])
        for p in product(range(1, 4), repeat=h):
            r = h + p.count(3)
            fee = 2 * (2 * h - r) + (7 * (r - h) + 1) // 2
            assert fee == r + (r + h + 1) // 2
            hist[h, r, fee] += 1
        for e in range(h + 1):
            assert (
                coordinate([3] * e + [1 + (j % 2) for j in range(h - e)])
                == 2 * h + (3 * e + 1) // 2
            )
    for r in range(1, 17):
        assert min(b for h, s, b in controls if r == s) == (7 * r + 3) // 4
    profiles = []
    for d in range(1, 12):
        ok = []
        for ell in range(d, 28):
            r = max(0, 16 - ell + d)
            if (7 * r + 3) // 4 <= 27 - ell:
                hs = [
                    h
                    for h in range(9)
                    if r <= 2 * h and max(2 * h, r + (r + h + 1) // 2) <= 27 - ell
                ]
                ok.append([ell, r, hs])
        if ok:
            profiles.append([d, ok[0], ok[-1]])
    return {
        "minimum": controls,
        "columns": [[*k, t] for k, t in sorted(hist.items())],
        "pencils": pencils(),
        "screen": profiles,
    }

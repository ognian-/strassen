"""Classify rectangles modulo signed pair gauges before exact elimination."""

from itertools import pairwise, permutations, product

from ..fiftyseven._magnitudes import cells
from ..fortyseven.common import get

REQUIRES = ("calibrations_cells",)


def key(n, w):
    # Equivalence here preserves scalar tests. Extra addresses are
    # rechecked before using any positive solution on an actual layout.
    m = 8 - n
    U = [x for j in w[:n] for x in divmod(j, 16)]
    V = [x for j in w[n:] for x in divmod(j, 16)]
    _, M = cells(n, w)
    a = [sum(M[i, j][3] for j in range(n, 8)) for i in range(n)]
    b = [sum(M[i, j][3] for i in range(n)) for j in range(n, 8)]
    pivots = [(a[i], b[j], i, j) for i in range(n) for j in range(m) if M[i, n + j][3]]
    best = max(p[:2] for p in pivots)
    original = [sum(((x & y).bit_count() % 2) << j for j, y in enumerate(V)) for x in U]
    bound = 1 << (2 * m)
    winner = None
    for A, B, I, J in pivots:
        if (A, B) != best:
            continue
        for perm in permutations([i for i in range(m) if i != J]):
            if any(b[i] < b[j] for i, j in pairwise(perm)):
                continue
            for z in product(range(2), repeat=m):
                cols = [(2 * j + k) ^ z[j] for j in (J, *perm) for k in range(2)]
                marked = []
                for x in original:
                    y = sum(((x >> j) & 1) << i for i, j in enumerate(cols))
                    marked.append(y if not y & 1 else (bound - 1) ^ y)
                for h in [2 * I, 2 * I + 1]:
                    y = [q ^ marked[h] for q in marked]
                    pairs = sorted(
                        (min(y[k], y[k + 1]), max(y[k], y[k + 1]))
                        for k in range(0, 2 * n, 2)
                        if k != 2 * I
                    )
                    result = (y[h ^ 1], *pairs)
                    if winner is None or result < winner:
                        winner = result
    return winner


def run(times, inputs):
    result = []
    for group in get("calibrations_cells", inputs):
        n = group["rows"]
        classes = {}
        for i, (w, status, *_) in enumerate(group["lists"]):
            if status == "possible":
                classes.setdefault(key(n, w), []).append(i)
        result.append([n, list(classes.values())])
    return result

"""Exact breakpoints in resale price and surviving identity."""

from fractions import Fraction as F
from itertools import combinations, product

from ..fortyseven.common import get
from .offers import weight


def paths(H, x, y):
    # (early distance, late 0, late 1, intermediary)
    d, e = H["late"]
    return [(H["early"][y][z], d[z][4], e[z][7 - x], z) for z in range(15) if z != x]


def ties(L, t):
    v = min(k * t + d for k, d, _ in L)
    return v, sorted(a for k, d, a in L if k * t + d == v)


def pieces(L):
    # Remove constant-price duplicates only for intersection generation.
    Q = sorted({(k, d) for k, d, _ in L})
    cuts = {F(0)} | {
        F(j - b, a - i)
        for (a, b), (i, j) in combinations(Q, 2)
        if a != i and (j - b) * (a - i) > 0
    }
    out = []
    for t in sorted(cuts):
        v, J = ties(L, t)
        K = [(k, d, a) for k, d, a in L if k * t + d == v]
        slopes = {k for k, d, _ in K}
        if t == 0 or len(slopes) > 1:
            k = min(slopes)
            out.append((t, J, k, v - k * t, sorted(a for h, d, a in K if h == k)))
    return out


def evaluate(G, t):
    _, _, k, p, _ = next(x for x in reversed(G) if x[0] <= t)
    return k * t + p


def table(G):
    return [[str(t), J, k, int(p), L] for t, J, k, p, L in G]


def supported(L):
    # Independent pruning for the deliberately separate-worsts price.
    keys = {p[:2] for p in L}
    names = {}
    for k, j, z in L:
        if not any((i, l) != (k, j) and i <= k and l <= j for i, l in keys):
            names.setdefault((k, j), z)
    return [(i, j, z) for (i, j), z in names.items()]


def events(*G):
    C = {v[0] for L in G for v in L}
    for R, S in combinations(G, 2):
        for (u, _, k, p, _), (v, _, h, q, _) in product(R, S):
            if k != h and (r := (q - p) / (k - h)) >= max(u, v):
                C.add(r)
    return sorted(C)


def compare(H, x, y):
    L = paths(H, x, y)
    blind = pieces([(k, max(a, b), z) for k, a, b, z in L])
    first = pieces([(k, a, z) for k, a, b, z in L])
    second = pieces([(k, b, z) for k, a, b, z in L])
    base = max(max(a, b) for k, a, b, z in L if z == y)
    split = pieces(
        supported(
            [
                (max(i, j), max(a, b), (z, r))
                for (i, a, _, z), (j, _, b, r) in product(L, repeat=2)
            ]
        )
    )
    once = [
        pieces([(row[0], row[1 + t], row[3]) for row in L if row[3] in [y, r]])
        for t, r in enumerate((4, 7 - x))
    ]
    threshold = max([F(0)] + [F(base - max(a, b), k) for k, a, b, z in L if k])
    target = min(
        max([F(0)] + [F(base - row[1 + j], row[0]) for row in L if row[0]])
        for j in range(2)
        if next(row[1 + j] for row in L if row[3] == y) == base
    )
    ranges = []
    for t in events(first, second, blind, split, *once):
        X, Y, Z, Q, A, B = (
            evaluate(p, t) for p in (first, second, blind, split, *once)
        )
        v = max(X, Y)
        assert v <= Q <= Z <= base
        assert v <= max(A, B) <= base
        if t > 0:
            assert (Z < base) == (t < threshold)
            assert (v < base) == (t < target)
        ranges.append([t, v, Q, Z, max(A, B)])

    def diff(j, l):
        v, t = max((r[j] - r[l], -r[0]) for r in ranges)
        return [str(v), str(-t)]

    assert 0 <= threshold <= target <= 1
    return [
        x,
        y,
        base,
        str(threshold),
        str(target),
        *[table(c) for c in (blind, first, second, split)],
        diff(2, 1),
        diff(3, 1),
        diff(4, 1),
    ]


def value(H, P, t, s, w, lock, known, resell):
    D = H["early"]

    def final(x, y, q):
        # q denotes the target type. Only the two strongest demands matter.
        r = 4 if q == 0 else 7 - x
        if q == 0 and 4 in P or q == 1 and P == (2, 5):
            return 0
        if q and x not in (2, 5):
            return None
        return s * w[y] + min(
            (t * D[y][z] + H["late"][q][z][r])
            for z in range(15)
            if z != x and (known and (resell or z in (y, r)) or z == y)
        )

    orders = [P, P[::-1]]

    def direct(q):
        return min(c for x, y in orders if (c := final(x, y, q)) is not None)

    if known and not lock:
        return max(direct(0), direct(1))
    v = []
    if not lock:
        v.append(max(direct(0), direct(1)))
    for x, y in orders:
        if x not in (2, 5):
            continue
        if known:
            v.append(max(final(x, y, 0), final(x, y, 1)))
        else:
            v.append(
                s * w[y]
                + min(
                    t * k + max(a, b)
                    for k, a, b, z in paths(H, x, y)
                    if resell or z == y
                )
            )
    return min(v)


def run(times, inputs):
    H = get("offers", inputs)
    panels = [compare(H, x, y) for x in (2, 5) for y in range(15) if x != y]
    w = [sum(map(weight, Q)) for Q in zip(*H["targets"])]
    population = [P for P in combinations(range(15), 2) if set(P) & {2, 5}]
    summary = []
    for W in [H["w"], w]:
        for s, t in product(
            (F(0), F(1, 2), F(2), F(3)), (F(0), F(1, 3), F(1, 2), F(2, 3), F(1))
        ):
            counts = []
            for lock in (1, 0):
                rows = [
                    [
                        value(H, P, t, s, W, lock, known, sale)
                        for known, sale in product(range(2), repeat=2)
                    ]
                    for P in population
                ]
                counts.append(
                    [
                        [
                            sum(r[i] < r[j] for r in rows),
                            str(max(r[j] - r[i] for r in rows)),
                        ]
                        for i, j in [(1, 0), (2, 0), (3, 2), (3, 1)]
                    ]
                )
            summary.append([W == w, str(s), str(t), counts])
    return {"two_registers": w, "orientations": panels, "count": summary}

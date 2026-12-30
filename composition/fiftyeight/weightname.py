"""The minimum positive population product retaining a full clock record."""

from functools import cache
from itertools import combinations

from .weighted import E, U, base, differences, mirror, mul


def population():
    points = {}
    for n in (21, 22):
        for j in range(30):
            for s in range(30):
                v = tuple(base()[n][mirror(30, s + j * a)] for a in U)
                points.setdefault(v, [n, s, j])
    return points


def find(points, low):
    import numpy as np

    # Stars and bars, quotiented by the physical unit action. A repeated
    # representative under that action can never work on a faithful orbit.
    rows = sorted(points, key=lambda r: len(set(r)))
    shifts = [tuple(U.index(a * t % 30) for a in U) for t in U]
    assert any(len({tuple(row[i] for i in g) for g in shifts}) == 8 for row in rows)
    assert all(any(value) for row in rows for value in row)
    keys = {x for row in rows for x in row}

    @cache
    def product(v):
        return E if not v else mul(product(v[:-1]), v[-1])

    def collision(w):
        codes = {}
        for row in rows:
            val = product(
                tuple(sorted(x for x, k in zip(row, w, strict=True) for _ in range(k)))
            )
            if val in codes:
                return codes[val], row
            codes[val] = row
        return None

    # For each observed coincidence prove all weights annihilating the
    # same integer exponent differences have this coincidence as well.
    def constraints(pair, w):
        a, b = pair
        Z = np.array(
            [
                [int(v == x) - int(u == x) for u, v in zip(a, b, strict=True)]
                for x in keys
            ],
            dtype=np.int64,
        )
        Z = Z[np.any(Z, axis=1)]
        h = Z @ w
        if np.any(h):
            j = int(np.nonzero(h)[0][0])
            Z = h[j] * Z - h[:, None] * Z[j]
        assert not np.any(Z @ w)
        return Z[np.any(Z, axis=1)]

    data = []
    cuts = []

    def screen(W, Z):
        return W[np.any(W @ Z.T, axis=1)]

    for n in range(24):
        bars = np.array(list(combinations(range(n + 7), 7)), dtype=np.int64)
        V = np.diff(bars, axis=1, prepend=-1, append=n + 7) - 1 + low
        key = 32 ** np.arange(7, -1, -1)
        for g in shifts[1:]:
            V = V[(V @ key) < (V[:, g] @ key)]
        count = len(V)
        for Z in cuts:
            if not len(V):
                break
            V = screen(V, Z)
        while len(V):
            w = tuple(int(x) for x in V[0])
            pair = collision(w)
            if pair is None:
                return {
                    "excluded": data,
                    "weights": w,
                    "learned": len(cuts),
                    "sum": sum(w),
                }
            Z = constraints(pair, w)
            cuts.append(Z)
            V = screen(V, Z)
        data.append([8 * low + n, count, len(cuts)])
    raise ValueError("outside search")


def deadlines(w):
    gaps = differences(w)
    distance = min(x.bit_count() for x in gaps)

    def serves(x, h):
        return all((d & x).bit_count() >= h for d in gaps)

    def arrival(h):
        return next(t for t in range(h, 31) if serves((1 << t) - 1, h))

    early = [arrival(h) for h in range(1, distance + 1)]
    menus = []
    parents = [0]
    for h, t in enumerate(early[:6], 1):
        for cost in range(h, t + 1):
            allowed = [sum(1 << j for j in q) for q in combinations(range(t), cost)]
            best = [x for x in allowed if serves(x, h)]
            if best:
                break
        parents = [
            x
            for x in best
            if any(
                (x & ((1 << early[h - 2]) - 1) if h > 1 else 0) == p for p in parents
            )
        ]
        menus.append(
            [
                t,
                cost,
                len(best),
                len(parents),
                [j + 1 for j in range(t) if best[0] >> j & 1],
            ]
        )
    return {
        "period": distance,
        "deadlines": early,
        "menus": menus,
        "gaps": sorted(gaps),
    }


def run(times, inputs):
    points = population()
    positive = find(points, 1)
    sparse = find(points, 0)
    profile = deadlines(positive["weights"])
    assert profile == deadlines(sparse["weights"])
    return {
        "distinct": len(points),
        "positive": positive,
        "sparse": sparse,
        "profile": profile,
    }

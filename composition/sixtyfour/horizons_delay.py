"""Balanced integral trades, chart singletons and an ordered deletion."""

from collections import Counter
from itertools import combinations, product

from ..sixtyone.horizons_prices import paley
from ._write import emit


def cut(values):
    return sum(int(bool(x)) << i for i, x in enumerate(values))


def verify(g, d, pre, suf):
    S = Counter(suf)
    cross = inside = 10**9
    for i, j in combinations(range(g * 4), 2):
        a = sum(w for x, w in pre.items() if (x >> i ^ x >> j) & 1)
        if i // 4 == j // 4:
            inside = min(
                inside, a + sum(w for x, w in S.items() if (x >> i ^ x >> j) & 1)
            )
        else:
            cross = min(cross, a)
    assert min(cross, inside) >= d and min(pre.values()) > 0, (cross, inside, d)
    return [g, d, sum(pre.values()), sum(S.values()), cross, inside]


def balanced(g, d, s):
    # For even d choose s balanced suffix cuts with even distance matrix.
    # For the one exceptional odd family use the indicated chart split.
    z, N = 4 * g, 2 * g
    a, b = z - 2, z - 1
    F = (1 << z) - 1

    def norm(x):
        return min(x, F ^ x)

    def put(U):
        return norm(sum(1 << j for j in U))

    O = [put(range(N))]
    t = [put(j for j in range(z) if (k & (j % 4)).bit_count() % 2) for k in (1, 2, 3)]
    y = 4 * (g // 2)
    if d % 2:
        assert s == 1
        suf = [t[0]]
        n = (11 * d + 3) // 6 if g == 3 else (19 * d + 7) // 10
        start = [
            put([*range(y // 2), *range(y, y + N - y // 2)]),
            put(range(y // 2, y + N - y // 2)),
        ]
    else:
        n = ((z - 1) * d - 2 * s + N - 1) // N
        suf = t[:1] * s if s % 2 == 0 else t + t[:1] * (s - 3)
        assert s != 1
        start = []
    if (n - len(start)) % 2:
        start += t
    start += O * (n - len(start))
    assert len(start) == n

    def dist(i, j):
        if d % 2:
            if (i < y) != (j < y):
                return d
            if i >= y and i // 4 == j // 4 and ((i ^ j) & 1):
                return d - 1
            return d + 1
        extra = n * N - ((z - 1) * d - 2 * s)
        ans = d - sum((x >> i ^ x >> j) & 1 for x in suf) if i // 4 == j // 4 else d
        return ans + extra * int(i ^ j == 1)

    w = Counter(start)

    def table():
        X = [[0] * z for i in range(z)]
        for i, j in combinations(range(z), 2):
            h = dist(i, j) - sum(q for x, q in w.items() if (x >> i ^ x >> j) & 1)
            assert h % 2 == 0
            X[i][j] = X[j][i] = h // 2
        assert all(not sum(r) for r in X)
        return X

    X = table()

    def trade(i, j, k, l, v):
        if not v:
            return
        pre = [u for u in range(z) if u not in {i, j, k, l}][: N - 2]
        for c, h, diff in ((i, j, v), (k, l, v), (i, l, -v), (k, j, -v)):
            w[put(pre + [c, h])] -= diff
            X[c][h] -= diff
            X[h][c] -= diff

    for i, j in combinations(range(a), 2):
        trade(i, j, a, b, X[i][j])
    for i in range(1, a):
        trade(i, a, 0, b, X[i][a])
    assert not any(map(any, table()))
    deficit = -sum(min(i, 0) for i in w.values())
    H = paley(z - 1)
    h0 = [k for k in range(z - 1) if sum(row[k] for row in H) == N]
    assert len(h0) == z - 1
    src = sorted(range(z), key=lambda j: H[j][0])
    paid = 0
    while min(w.values()) < 0:
        q = min(w, key=w.get)
        stride = -w[q]
        paid += stride
        dst = sorted(range(z), key=lambda j: q >> j & 1)
        for k in range(z - 1):
            v = put(dst[i] for i, u in enumerate(src) if H[u][k])
            w[v] += stride
    p = +w
    out = verify(g, d + paid * N, p, suf)
    assert out[2] == n + (z - 1) * paid
    return {
        "base": [d, s, n],
        "negative": deficit,
        "blocks": paid,
        "receipt": out,
        "prefix": sorted(p.items()),
        "tail": suf,
    }


def h(a, i):
    return 1 - 2 * ((a & i).bit_count() % 2)


def star():
    cols = []

    def add(f, count=1):
        col = cut(f(i, x) == 1 for i in range(5) for x in range(4))
        assert col.bit_count() == 10
        cols.extend([col] * count)

    for j, k in product(range(4), repeat=2):

        def step(i, x, j=j, k=k):
            if i == 4:
                return 1 - 2 * (x == j)
            if i == j:
                return 1 - 2 * (x == k)
            return 1 if i == (j ^ 2) else -1

        add(step)
    for c in (1, 2, 3):
        q = 3 + 4 * h(c, 2)

        def fix(i, x, c=c, q=q):
            return h(c, x) if i == 4 else h(c, i) * (1 if q > 0 else -1)

        add(fix, abs(q))
    for j, c, v in product(range(4), (1, 2, 3), (-1, 1)):

        def leaf(i, x, j=j, c=c, v=v):
            if i == j:
                return h(c, x) * v
            return 1 if i in (4, (j + 1) % 4) else -1

        add(leaf, 3)
    tail = []
    for i in range(5):
        widths = (
            [29 - 4 - (7 if c == 1 else 1) for c in (1, 2, 3)] if i == 4 else [22] * 3
        )
        tail.append(
            [
                h(c, x)
                for c, m in enumerate(widths, 1)
                for _ in range(m)
                for x in range(4)
            ]
        )
    suf = [cut(row[4 * j + x] > 0 for row in tail for x in range(4)) for j in range(66)]
    return [verify(5, 58, Counter(cols), suf), cols, suf]


def three():
    q = [
        245,
        250,
        438,
        636,
        1257,
        1836,
        462,
        669,
        843,
        993,
        1083,
        1671,
        1746,
        1944,
        819,
        1638,
        1365,
    ]
    s = [2730]
    return [verify(3, 9, Counter(q), s), q, s]


def run():
    return {
        "exception": three(),
        "three": balanced(3, 3, 1),
        "five": balanced(5, 7, 1),
        "star": star(),
        "even": [
            balanced(5, d, s)
            for d, s in (
                (4, 3),
                (6, 2),
                (8, 2),
                (10, 5),
                (12, 4),
                (14, 8),
                (16, 7),
                (18, 6),
                (10, 0),
                (2, 0),
                (4, 0),
                (6, 0),
                (8, 0),
            )
        ],
    }


if __name__ == "__main__":
    emit(run)

"""Literal five-menu constructions with small step sizes."""

from collections import Counter
from itertools import combinations, product

from ..sixtyfour.horizons_delay import cut, h, paley, star, verify
from ._write import emit

H = paley(19)
F = (1 << 20) - 1


def mask(A):
    return sum(1 << j for j in A)


def canon(a):
    return min(a, F ^ a)


blocks = [mask(i for i in range(20) if H[i][j]) for j in range(19)]


def make(Q):
    X = [[0] * 20 for _ in range(20)]
    for i, j in combinations(range(20), 2):
        u = (
            7
            if ((i < 8) != (j < 8))
            else 6
            if i >= 8 and i // 4 == j // 4 and ((i ^ j) & 1)
            else 8
        )
        d = u - sum((x >> i ^ x >> j) & 1 for x in Q)
        assert not d % 2
        X[i][j] = X[j][i] = d // 2
    return X


def solve(seed):
    X = make(seed)
    q = Counter(seed)

    def place(x):
        src = blocks[0]
        dest = sorted(range(20), key=lambda i: x >> i & 1)
        p = sorted(range(20), key=lambda i: src >> i & 1)
        for val in blocks:
            z = canon(mask(d for i, d in zip(p, dest) if val >> i & 1))
            q[z] += 1

    paid = steps = 0
    while any(map(any, X)):
        best = None
        for i, j in ((i, j) for i in range(20) for j in range(20) if X[i][j] > 0):
            for k in range(20):
                if X[j][k] >= 0:
                    continue
                for l in range(20):
                    if i == l or X[k][l] <= 0:
                        continue
                    delta = X[i][l] < 0
                    a, c = mask([i, j]), mask([k, l])
                    for x in q:
                        if q[x] <= 0:
                            continue
                        if x & (a | c) not in (a, c):
                            continue
                        cnt = 1 + int(q[canon(x ^ a ^ c)] > 0)
                        score = (delta, cnt)
                        if best is None or score > best[0]:
                            best = score, i, j, k, l, x
                        break
        assert best
        (_, cnt), i, j, k, l, x = best
        a, c = mask([i, j]), mask([k, l])
        y = canon(x ^ a ^ c)
        if not q[y]:
            paid += 1
        assert q[x] > 0
        q[x] -= 1
        q[y] -= 1
        q[canon(x ^ mask([j, l]))] += 1
        q[canon(x ^ mask([i, k]))] += 1
        for u, v, coef in ((i, j, 1), (k, l, 1), (j, k, -1), (i, l, -1)):
            X[u][v] -= coef
            X[v][u] -= coef
        steps += 1
    neg = [x for x in q for _ in range(-q[x])]
    paid = 0
    while neg:
        x = min(neg, key=lambda x: sum((x & y).bit_count() == 5 for y in neg))
        neg.remove(x)
        matches = [y for y in neg if (x & y).bit_count() == 5]
        if not matches:
            place(x)
        else:
            y = min(matches, key=lambda y: sum((z & y).bit_count() == 5 for z in neg))
            neg.remove(y)
            dest = sorted(range(20), key=lambda i: (x >> i & 1, y >> i & 1))
            p = sorted(
                range(20), key=lambda i: (blocks[0] >> i & 1, blocks[1] >> i & 1)
            )
            for val in blocks:
                z = canon(mask(d for i, d in zip(p, dest) if val >> i & 1))
                q[z] += 1
        paid += 1
    return (
        sorted((+q).items()),
        paid,
        steps,
        verify(5, 7 + paid * 10, +q, [mask(range(1, 20, 2))]),
    )


def codes(m):
    # 20 rows each from Hadamard orders 20,24,28,32,36.
    n = 4 * m
    if n in (20, 24):
        return paley(n - 1)[:20]
    if n == 32:
        return [[int(h(i, j) > 0) for j in range(1, 32)] for i in range(20)]
    if n == 28:

        def add(a, b):
            return sum((((a // e) + (b // e)) % 3) * e for e in (1, 3, 9))

        def inv(a):
            return add(a, a)

        def square(a):
            p, q, r = (a // e % 3 for e in (1, 3, 9))
            return (
                (p * p + 2 * q * r) % 3
                + 3 * ((2 * p * q + 2 * q * r + r * r) % 3)
                + 9 * ((q * q + 2 * p * r + r * r) % 3)
            )

        S = {square(i) for i in range(1, 27)}
        assert len(S) == 13
        return [[0] * 27] + [
            [int(add(j, inv(i)) not in S) for j in range(27)] for i in range(19)
        ]
    assert n == 36
    S = {i * i % 17 for i in range(1, 17)}

    def c(i, j):
        if i == j:
            return 0
        if not i or not j:
            return 1
        return 1 if (i - j) % 17 in S else -1

    U = []
    for y in range(20):
        row = []
        a, i = divmod(y, 18)
        for x in range(36):
            b, j = divmod(x, 18)
            z = c(i, j)
            row.append(
                (z if not (a and b) else -z) + int(i == j) * (1 if not (a or b) else -1)
            )
        U.append([int(z == row[0]) for z in row[1:]])
    return U


def early(R, E):
    # Choose u_j earliest repeats allocated to chart j, w_j orthogonal signed lengths.
    from itertools import product as states

    m = 10 * E - R
    for A in states((1, 2, 3), repeat=E):
        for W in states((0, 8, 12, 16), repeat=3):
            if sum(W) == 4 * (7 * E - R) and all(
                2 * A.count(j) + W[j - 1] <= m for j in (1, 2, 3)
            ):
                return A, W


def middle(R, E):
    q, W = early(R, E)

    def mark(i, j, x, c, sign):
        if i == j:
            return sign * h(c, x)
        return 1 if (i - j) % 5 in (1, 4) else -1

    V = []
    for c, j, sgn in product(q, range(5), (-1, 1)):
        V.append(cut(mark(i, j, x, c, sgn) > 0 for i in range(5) for x in range(4)))
    suffix = []
    for c, w in enumerate(W, 1):
        H = (
            [[0] + row for row in paley(11)]
            if w == 12
            else [[int(h(i, j) > 0) for j in range(w)] for i in range(5)]
        )
        for j in range(w):
            V.append(
                cut((H[i][j] == int(h(c, x) > 0)) for i in range(5) for x in range(4))
            )
        suffix.extend(
            [cut(h(c, x) > 0 for i in range(5) for x in range(4))]
            * (10 * E - R - 2 * q.count(c) - w)
        )
    assert len(suffix) == R
    return verify(5, 2 * (10 * E - R), Counter(V), suffix), q, W, V, suffix


ARMS = [(r, 2) for r in (2, 3, 4, 5, 6, 7, 8, 10, 12)] + [(16, 3), (18, 3)]


def covered(d, n, oddcut):
    D = d + d % 2
    t = n + d % 2
    Y = 3 * t - 5 * D
    R = 19 * (D // 2) - 5 * t
    if R <= 0:
        return D >= 10
    if R == 1:
        return d >= (oddcut if d % 2 else 48)
    for count in range(7):
        a, b = R - 66 * count, Y - count
        if a < 0 or b < 0:
            break
        if not a % 7:
            return True
        for r, E in ARMS:
            if a >= r and (a - r) % 7 == 0 and b >= 14 * E - 2 * r:
                return True
    return False


def run():
    seed = [
        89708,
        331407,
        398822,
        413521,
        501861,
        59851,
        254999,
        206761,
        465242,
        179416,
        103381,
        48946,
        324380,
        258754,
    ]
    trades = solve(seed)
    highs = []
    for m in range(5, 10):
        code = codes(m)
        prefix = [cut(ids) for ids in zip(*code, strict=True)]
        highs.append([verify(5, 2 * m, Counter(prefix), []), prefix])
    gaps = []
    for d in range(1, 501):
        D = d + d % 2
        for t in range((5 * D + 2) // 3, (19 * D + 9) // 10 + 1):
            if not covered(d, t - d % 2, trades[-1][1]):
                gaps.append([d, t - d % 2])
    return {
        "start": seed,
        "odd": trades,
        "middle": [middle(r, E) for r, E in ARMS],
        "full": highs,
        "residual": gaps,
        "star": star()[0],
    }


if __name__ == "__main__":
    emit(run)

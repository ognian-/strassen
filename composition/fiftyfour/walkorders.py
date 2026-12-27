"""Finite check of strip identities, inequalities and equality classification."""

from collections import Counter
from itertools import combinations
from math import comb, isqrt


def stripcheck(W, n):
    """W is a nonempty Eulerian multiset of pairs of integer coordinates."""
    V = {a for a, _ in W}
    assert Counter(a for a, _ in W) == Counter(b for _, b in W)
    y0 = min(y for _, y in V) - 1
    m = max(y for _, y in V) - y0
    v = [0] * (m + 1)
    for _, y in V:
        v[y - y0] += 1
    assert min(v[1:]) > 0
    a, e, p, down, q, r, b = ([0] * (m + 1) for _ in range(7))
    L = Counter(W)
    for ((x, y), (xx, yy)), mul in L.items():
        i = min(y, yy) - y0
        if y == yy:
            assert xx == x + 1
            a[i] += 1
            e[i] += mul
        elif y < yy:
            assert yy == y + 1 and xx == x
            p[i] += mul
            q[i] += x * mul
            r[i] -= xx * mul
            b[i] += mul - 1
        else:
            assert yy == y - 1 and xx == x - 1
            down[i] += mul
            r[i] += x * mul
            q[i] -= xx * mul
            b[i] += mul - 1
    assert p == down and sum(p) == sum(e) == n
    T = [x - y for x, y in zip(v, a, strict=True)]
    assert min(T[1:]) >= 1
    assert all(e[i] == q[i] + r[i - 1] for i in range(1, m + 1))
    Q, R = [0] * (m + 1), [0] * (m + 1)
    for i in range(1, m):
        assert q[i] + r[i] == p[i]
        assert v[i] - p[i] >= (q[i] > 0) - b[i]
        assert v[i + 1] - p[i] >= (r[i] > 0) - b[i]
        Q[i] = T[i + 1] - (r[i] > 0) + b[i]
        R[i] = T[i] - (q[i] > 0) + b[i]
        assert q[i] - q[i + 1] <= Q[i] and r[i] - r[i - 1] <= R[i]
    pm = sum(max(0, x) for x in q + r)
    tel = sum(sum(Q[i:]) for i in range(1, m) if q[i] > 0)
    tel += sum(sum(R[1 : i + 1]) for i in range(1, m) if r[i] > 0)
    A = sum(T) - m
    B = sum(b)
    d = m + A + B
    F = len(L) - len(V) + 1
    assert d == 2 * n + 1 - F
    assert n <= pm <= tel <= comb(m, 2) + (m - 1) * A + m * B
    assert n <= comb(d, 2) - A - comb(A + B, 2)
    if n == comb(d, 2):
        assert A == B == 0 and a == e
        assert p[1:-1] in (list(range(1, m)), list(range(m - 1, 0, -1)))
        sign = 1 if any(q) else -1
        U = {(sign * x, sign * y) for x, y in V}
        o, h = min(U)
        assert {(x - o, y - h) for x, y in U} == {
            (i, j) for i in range(d) for j in range(i + 1)
        }
        assert all(
            ((x + dx, y + dy) in V) == (((x, y), (x + dx, y + dy)) in L)
            for x, y in V
            for dx, dy in ((1, 0), (0, 1), (-1, -1))
        )
    return F, min(q + r) < 0, A, B


def check(limit=4):
    result = []
    for n in range(1, limit + 1):
        lifts = ((1, 0), (0, 1), (-1, -1))
        count = Counter()
        for E in combinations(range(3 * n), n):
            for N in combinations(sorted(set(range(3 * n)) - set(E)), n):
                W = []
                z = (0, 0)
                for i in range(3 * n):
                    u, v = lifts[0 if i in E else 1 if i in N else 2]
                    y = z[0] + u, z[1] + v
                    W.append((z, y))
                    z = y
                count[stripcheck(W, n)] += 1
        hist = Counter()
        for (f, neg, _, _), freq in count.items():
            hist[f] += freq
        assert max(hist) == 2 * n - (isqrt(8 * n) + 1) // 2
        result.append(
            (
                n,
                [hist[x] for x in range(1, max(hist) + 1)],
                sum(freq for (_, b, _, _), freq in count.items() if b),
            )
        )
    return result


def equality_count(k):
    """Balanced words on n=binom(k+1,2) attaining the sharp bound."""
    n = comb(k + 1, 2)
    U = [(x, y) for x in range(k + 1) for y in range(x + 1)]
    idx = {p: i for i, p in enumerate(U)}
    adj = [[0] * len(U) for p in U]
    for i, (x, y) in enumerate(U):
        for u, v in ((1, 0), (0, 1), (-1, -1)):
            if (x + u, y + v) in idx:
                j = idx[x + u, y + v]
                adj[i][j] -= 1
                adj[i][i] += 1
    # Delete last row and column. Fraction-free elimination.
    N = len(U) - 1
    prev = 1
    for i in range(N - 1):
        for j in range(i + 1, N):
            for h in range(i + 1, N):
                numerator = adj[j][h] * adj[i][i] - adj[j][i] * adj[i][h]
                adj[j][h], rem = divmod(numerator, prev)
                assert rem == 0
        prev = adj[i][i]
    trees = adj[N - 1][N - 1]
    return k, n, trees, 6 * n * trees * (1 << comb(k - 1, 2))


def tree_orders(k, trees):
    """Split every last-exit prefix and replay every decoded tour through k=4."""
    from sympy import ZZ
    from sympy.polys.matrices import DomainMatrix

    from .walkfaces import patch

    n = comb(k + 1, 2)
    E, _ = patch(n)
    V = sorted({a for a, _ in E})
    J = {a: j for j, a in enumerate(V)}
    R = J[(0, 0)]
    exits = [sorted(J[b] for a, b in E if a == p) for p in V]
    assert R == 0 and len(exits[0]) == 1
    t = len(V) - 1

    def row(i, U):
        return [len(U) * (i == j) - int(j in U) for j in range(1, t + 1)]

    M = [row(i, exits[i]) for i in range(1, t + 1)]

    def det():
        return int(DomainMatrix.from_list(M, ZZ).det())

    assert det() == trees
    visited = set()
    calls = Counter()

    def descend(i, orders, total):
        if i > t:
            assert total == 1
            mixed = [j for j in range(1, t + 1) if len(orders[j]) == 3]
            for mask in range(1 << len(mixed)):
                left = [list(reversed(W)) for W in orders]
                for h, j in enumerate(mixed):
                    if mask >> h & 1:
                        left[j][1], left[j][2] = left[j][2], left[j][1]
                walk = [R]
                while left[walk[-1]]:
                    walk.append(left[walk[-1]].pop())
                assert walk[-1] == R and len(walk) == 3 * n + 1
                assert tuple(walk) not in visited
                visited.add(tuple(walk))
            return
        prev = M[i - 1]
        sizes = []
        for x in exits[i]:
            M[i - 1] = row(i, [x])
            a = det()
            sizes.append(a)
            calls[bool(a)] += 1
            if a:
                descend(i + 1, orders + [[u for u in exits[i] if u != x] + [x]], a)
        M[i - 1] = prev
        assert min(sizes) >= 0 and sum(sizes) == total

    descend(1, [exits[0]], trees)
    assert len(visited) == trees * 2 ** comb(k - 1, 2)
    return [k, len(visited), calls[True], calls[False]]


def run(times, inputs):
    import json

    from .walkfaces import patch

    A = json.loads((inputs / "walkfaces.json").read_text())["face_hist"]
    rows = check()
    for n, hist, _ in rows:
        assert hist == A[n - 1][-1]
    for n in range(1, 151):
        G, T = patch(n)
        assert stripcheck(G, n)[0] == len(T) == 2 * n - (isqrt(8 * n) + 1) // 2
    orders = [equality_count(k) for k in range(1, 11)]
    for k, n, trees, words in orders:
        if n <= len(A):
            assert words == A[n - 1][-1][-1]
    return {
        "strip_checks": rows,
        "triangular": orders,
        "decoded": [tree_orders(k, t) for k, n, t, _ in orders if k <= 4],
    }

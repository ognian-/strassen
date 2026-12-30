"""Exact capacity of a graph of version families. Verify the general offset update."""

from itertools import combinations, pairwise, product
from random import Random

from ..fiftyseven.choicesbase import normalized


def capacity(n, edges, q):
    costs = []
    for h in (1, 2, q):
        best = [0] * (2 * h + 1)
        for v in product(range(h + 1), repeat=n):
            j = max(v[a] + v[b] for a, b in edges)
            best[j] = max(best[j], sum(v))
        costs.append(best)
    r, s = costs[0][1], costs[1][2]
    answer = []
    for j in range(2 * q + 1):
        m = min(j, 2 * q - j)
        answer.append(max(j - q, 0) * n + (m // 2) * s + (m % 2) * r)
    assert costs[2] == answer
    return answer


def move(x, a, K, Q):
    # Units of 1/Q. The predecessor transitions come from increasing
    # the maximum number of keys that one deletion can lose.
    p = len(x)
    h = [0]
    for i in range(1, p + 1):
        h.append(min(h[-1] + Q, (K[-1] - K[p - i]) * a))
    y = sorted(x[i] + h[i + 1] - h[i] for i in range(p))
    result = []
    cells = {}
    for v in y:
        cells.setdefault(v // Q, []).append(v % Q)
    for k, row in sorted(cells.items()):
        s = sum(row)
        for _ in row:
            result.append(k * Q + min(s, Q))
            s = max(0, s - Q)
    return sorted(result)


def compare(K, fees, Q):
    p = len(K) - 1
    x = [0] * p
    X = [0] + [11 * Q] * (len(fees) + 2)
    for h, a in enumerate(fees, 2):
        X = [0] + [
            min((K[-1] - w) * a + max(z, s + (11 + j) * Q) for j, w in enumerate(K))
            for z, s in zip(X[1:], X)
        ]
        x = move(x, a, K, Q)
        d = [(11 * min(i, h) + p * i) * Q - u for i, u in enumerate(X)]
        assert d == [sum(max(0, i * Q - y) for y in x) for i in range(len(X))]
        assert x == [
            sum(Q - max(0, min(Q, v - u - j * Q)) for u, v in pairwise(d))
            for j in range(p)
        ]
    return x


def rank(rows):
    # Integral elimination with explicit pivots.
    a = [list(r) for r in rows]
    i = 0
    which = []
    for k in range(len(a[0])):
        j = next((j for j in range(i, len(a)) if a[j][k]), None)
        if j is None:
            continue
        a[i], a[j] = a[j], a[i]
        for j in range(i + 1, len(a)):
            u, v = a[i], a[j]
            a[j] = [y * u[k] - x * v[k] for x, y in zip(u, v, strict=True)]
        which.append(k)
        i += 1
    return which


def derivative(fees, K, Q):
    # Keep linear forms with gradients. Reject every accidental tie,
    # including a non-unique final price if its alternative slopes differ.
    p = len(K) - 1
    n = len(fees)
    D = [(i * p * Q, (0,) * n) for i in range(n + 3)]

    def step(a, l):
        out = [D[0]]
        for i in range(1, len(D)):
            opts = []
            for j in range(p + 1):
                u, x = D[i]
                v, y = D[i - 1]
                v += j * Q
                c = K[-1] - K[p - j]
                r = min(u, v)
                for w, z in ((u, x), (v, y)):
                    if w == r:
                        g = list(z)
                        if l < n:
                            g[l] -= c
                        opts.append((r - c * a, tuple(g)))
                        if u != v:
                            break
            v, g = max(opts)
            if any(k == v and h != g for k, h in opts):
                return None
            out.append((v, g))
        return out

    for i, a in enumerate(fees):
        D = step(a, i)
        if D is None:
            return None
    d = step(1, n)
    if d is None:
        return None
    b = [list(g) for v, g in D]
    after = [list(g) for v, g in d]
    if b != after or len(rank(b)) != p:
        return None
    rows = rank(list(zip(*b, strict=True)))
    return {
        "columns": rank(b),
        "rows": rows,
        "slopes": [b[i] for i in rows],
        "fees": fees,
        "deficits": [v for v, g in D],
        "offsets": compare(K, fees, Q),
    }


def samples(K):
    gen = Random(5824)
    Q = 997
    for j in range(240):
        m = (930, 489, 299, 640)[j % 4]
        fees = [gen.randrange(1, m) for _ in range((9, 12, 16, 16)[j % 4])]
        z = derivative(fees, K, Q)
        if z:
            return [Q, j, z]
    return [Q, None, None]


def run(times=None, inputs=None):
    e = list(combinations(range(4), 2))
    small = []
    types = {}
    for m in range(1, 64):
        g = [t for j, t in enumerate(e) if m >> j & 1]
        if len(set().union(*map(set, g))) < 4:
            continue
        k = capacity(4, g, 3)
        small.append((m, k))
        types[tuple(k)] = None
    K = [capacity(3, [(0, 1), (1, 2)], 2), capacity(3, [(0, 1), (1, 2), (2, 0)], 2)]
    cases = []
    for k in (*types, *K):
        for fees in product(range(4), repeat=3):
            compare(k, fees, 4)
        cases.append([list(k), compare(k, [1] * 24, 12)])
    return normalized(
        {
            "odd": allodd(),
            "graphs": small,
            "catalogue": cases,
            "rank": [[k, samples(k)] for k in K],
        }
    )


def uniform(r, fees):
    # On every odd size m=r+2k use integer scale 997*m.
    # Encode the bill at k=0 and its forward difference in k.
    # Reject if a comparison is unstable anywhere on k>=0.
    zeros = (0,) * len(fees)

    def pivot(L, sign):
        v = max(L, key=lambda row: (row[0] * sign, row[1] * sign))
        for w in L:
            if (v[1] - w[1]) * sign < 0 or (w[0] == v[0] and w != v):
                return None
        return v

    D = [(4 * i * 997 * r, 4 * i * 1994, zeros) for i in range(len(fees) + 3)]
    before = None
    for i, f in enumerate([3 * a for a in fees] + [1]):
        nxt = [D[0]]
        for k in range(1, len(D)):
            opts = []
            for j in range(5):
                a, b, g = D[k - 1]
                prior = (a + j * 997 * r, b + j * 1994, g)
                V = pivot([prior, D[k]], -1)
                if V is None:
                    return False
                a, b, g = V
                s = (r * j + 1) // 2
                if i < len(fees):
                    g = g[:i] + (j,) + g[i + 1 :]
                opts.append((a - s * f, b - j * f, g))
            row = pivot(opts, 1)
            if row is None:
                return False
            nxt.append(row)
        D = nxt
        if i >= len(fees) - 1:
            G = [[z[2][k] for k in [0, 10, 12, 13]] for z in D[7:11]]
            assert G == [[0, 0, 1, 1], [0, 1, 2, 2], [0, 1, 2, 3], [4, 4, 4, 4]]
            if before is not None:
                assert G == before
            before = G
    return True


def triangle():
    K = [0, 1, 3, 4, 6]
    Q = 7
    # Search modulo a common integral translation for a chamber with
    # four nonintegral offsets. Perturb its prices and certify rank.
    P = {(0,) * 4: []}
    rows = list(P)
    for x in rows:
        for i in range(1, 5):
            y = move(x, i, K, Q)
            t = tuple(u - y[0] // Q * Q for u in y)
            if t not in P:
                P[t] = P[x] + [i]
                rows.append(t)
                if all(u % Q for u in t):
                    return P[t], t, len(P)
    raise AssertionError


def allodd():
    base, t, count = triangle()
    rng = Random(5824)
    fees = [997 * v // 7 + rng.randrange(-6, 7) for v in base]
    results = []
    for r in range(3, 107, 2):
        hit = derivative([3 * v for v in fees], [r * j // 2 for j in range(5)], 997 * r)
        assert (
            hit and hit["rows"] == [7, 8, 9, 10] and hit["columns"] == [0, 10, 12, 13]
        )
        m = (r + 1) // 2
        minor = [[z[j] for j in hit["columns"]] for z in hit["slopes"]]
        assert minor == [
            [0, -m if r == 3 else 0, -m, -m],
            [0, -m, -r, -r],
            [0, -m, -r, -r - m],
            [-2 * r] * 4,
        ]
        results.append([r, hit["offsets"]])
    assert uniform(107, fees)
    return {
        "order": base,
        "point": t,
        "count": count,
        "margins": fees,
        "finite": results,
        "tail": 107,
    }

"""Protect one edge in every layer while repairing the other two thirds."""

from collections import Counter
from itertools import permutations

from ..fiftyseven.horizons_levels import layer


def journey(X, Y, start, B, first=False):
    d = len(X) // 3
    P = list(start)
    I = range(3 * d)
    steps = []
    branches = Counter()

    def state():
        return [layer(X[i], Y[P[i]], d) for i in I]

    def swap(i, j, tag):
        if i == j:
            return
        P[i], P[j] = P[j], P[i]
        h = state()
        assert set(range(d)) <= set(h) and h.count(d) <= B
        branches[tag] += 1
        steps.append([i, j, tag])

    A = state()
    if first:
        assert A.count(d) == B + 1
        i = A.index(d)
        for j in range(d):
            if X[j] == X[i] or Y[P[j]] == X[i]:
                continue
            if A.count(A[j]) > 1 or A[j] in (
                layer(X[j], X[i], d),
                layer(Y[P[j]], X[i], d),
            ):
                swap(i, j, "launch")
                break
        else:
            raise AssertionError
        A = state()
    assert A.count(d) <= B
    U = {j: A.index(j) for j in range(d)}
    needed = set(U)
    while needed:
        free = sorted(set(I) - set(U.values()))
        blocked = [i for i in free if X[i] == Y[P[i]]]
        heavy = None
        if len(blocked) == B:
            i = blocked[0]
            r = X[i]
            q = next((j for j in free if r not in (X[j], Y[P[j]])), None)
            if q is not None:
                swap(i, q, "clear")
            else:
                branches["heavy"] += 1
                heavy = r
        pool = [
            i for i in free if P.index(i) in free and layer(X[i], Y[i], d) in needed
        ]
        assert len(pool) >= len(needed)
        i = next(i for i in pool if heavy is None or heavy in (X[i], Y[i]))
        swap(i, P.index(i), "secure")
        h = layer(X[i], Y[i], d)
        U[h] = i
        needed.remove(h)
    while any(i != P[i] for i in I):
        i = next((i for i in I if X[i] == Y[P[i]]), next(i for i in I if i != P[i]))
        swap(i, P.index(i), "sort")
    assert len(steps) <= 4 * d - 1 + int(first)
    assert Counter(state()) == dict.fromkeys(range(d), 3)
    return dict(branches), steps


def staircase(q, B, extra):
    d = 2 * q + extra
    c = 0
    early = []
    late = []
    for j in range(q):
        M = 9**j
        early.extend([(c + 8 * M, c + 7 * M), (c + 8 * M, c + 5 * M)])
        late.extend([(c + 7 * M, c)] * 2 + [(c + 2 * M, c + 2 * M)] * 2)
        c += M
    if extra:
        early.append((c, c + 9**q))
        late.extend([early[-1]] * 2)
    X, Y = map(list, zip(*(early + late), strict=True))
    k = 2 * min(q, (B + 1) // 2)
    pairs = [(2 * j + t, d + 4 * j + 2 + t) for t in (0, 1) for j in range(q)]
    swaps = pairs[:k]
    for i in range(k, 2 * q, 2):
        (a, b), (u, v) = pairs[i : i + 2]
        Y[b], Y[v] = Y[v], Y[b]
        swaps.extend([(b, u), (v, a), (v, b)])
    assert sorted(layer(x, y, d) for x, y in zip(X[:d], Y[:d], strict=True)) == list(
        range(d)
    )
    P = list(range(3 * d))
    for i, j in swaps:
        Y[i], Y[j] = Y[j], Y[i]
    for i, j in reversed(swaps):
        P[i], P[j] = P[j], P[i]
    assert len(swaps) == 3 * q - k // 2
    return [d, B, q, X, Y, P, [[i, j, "stair"] for i, j in swaps]]


def ratio(a):
    # 0 is the dominant color. 1,2,3 are the triangle vertices.
    # 4,5,6 are z and the two spare colors.
    tri = [1, 2, 3]

    def label(x, y):
        x, y = sorted((x, y))
        if x == y:
            return -1
        if y in tri:
            return y if not x else 6 - x - y
        if x in tri and y == 4:
            return 1
        if x in (11, 12, 13) and y == x + 10:
            return x - 10
        return 4

    old = [(1, 2), (2, 3), (3, 1), (4, 0)] * a
    late = [(10 + i, 20 + i) for i in tri] * (a - 1) + [(5, 6)] + [(0, 6)] * (2 * a - 2)
    X = [x for x, y in late] + [0] * (3 * a)
    Y = [y for x, y in late] + [0] * (3 * a)
    end = [(4, 0)] * a + [(j, 0) for j in tri] * a + [(0, j) for j in tri] * a + late
    assert Counter(x for x, y in old) + Counter(X) == Counter(x for x, y in end)
    assert Counter(y for x, y in old) + Counter(Y) == Counter(y for x, y in end)
    assert Counter(label(x, y) for x, y in end) == dict.fromkeys(range(1, 5), 3 * a - 1)
    assert X.count(0) + Y.count(0) - len(X) == 2
    assert all(label(0, x) == 4 for x in set(X + Y) - {0})
    for x in tri:
        for y in tri:
            if x != y:
                assert label(x, y) not in (label(0, x), label(y, 0))
                assert layer(x, y, 3) in (layer(0, x, 3), layer(y, 0, 3))
    return [a, len(X), X.count(0), Y.count(0), len(end)]


def chain(a):
    n = 2 * a + 2
    d = n + 1
    old = [(0, 1)] * a
    end = [(0, 1)] * (3 * a - 1)
    for i in range(1, n + 1):
        x = 3 ** (i - 1)
        old.extend([(x, 4 * x)] * a)
        if i >= 2:
            end.extend([(0, 4 * x), (x, 0)] * a)
        end.extend([(1, 1 + 3**i)] * (a - 1))
    end.extend([(1, 1 + 3**n), (4 + 3**n, 4)] * a)

    def profile(T):
        return Counter(layer(x, y, d) for x, y in T)

    assert profile(old) == dict.fromkeys(range(d), a)
    assert profile(end) == dict.fromkeys(range(d), 3 * a - 1)
    X, Y = [Counter(t[i] for t in end) for i in (0, 1)]
    for x, y in old:
        X[x] -= 1
        Y[y] -= 1
        if x:
            assert layer(0, y, d) == layer(x, 0, d) == layer(x, y, d) - 1
    for T in (X, Y):
        assert all(t >= 0 and (not t or not k or k % 3) for k, t in T.items())
    assert X[0] + Y[0] - sum(X.values()) == 2
    return [
        a,
        d,
        sum(X.values()),
        sorted((k, t) for k, t in X.items() if t),
        sorted((k, t) for k, t in Y.items() if t),
    ]


def run(times=None, inputs=None):
    panels = []
    for X, Y in [
        ([0, 0, 0, 1, 2, 6], [1, 3, 6, 0, 0, 0]),
        ([0, 0, 1, 1, 2, 2], [1, 3, 2, 4, 0, 5]),
    ]:
        for B in (1, 2):
            kinds = Counter()
            counts = Counter()
            samples = {}
            for P in permutations(range(6)):
                A = [layer(X[i], Y[j], 2) for i, j in enumerate(P)]
                if not {0, 1} <= set(A) or A.count(2) > B:
                    continue
                q, t = journey(X, Y, P, B)
                counts[len(t)] += 1
                kinds.update(q)
                for k in q:
                    samples.setdefault(k, [P, t])
            panels.append([X, Y, B, sorted(counts.items()), dict(kinds), samples])
    H = []
    for d in range(2, 11):
        Q = [3**i for i in range(d)]
        X = Q + [0] * (2 * d)
        Y = [0] * d + [2 * x for x in Q] + Q
        early = list(range(d, 2 * d))
        P = early + list(range(d)) + list(range(2 * d, 3 * d))
        for B in (d - 2, d - 1, d):
            if B < 1:
                continue
            h = sum(x == 0 for x in X[d:]) + sum(Y[i] == 0 for i in P[d:]) - 2 * d
            assert h == d
            path = journey(X, Y, P, B, h > B)[1] if h <= B + 1 else None
            H.append([d, B, h, X, Y, P, path])
    small = [
        staircase(q, b, e) for q in (2, 3, 4, 8) for b in (0, 1, 2) for e in (0, 1)
    ]
    return {
        "complete": panels,
        "dominant": H,
        "staircase": small,
        "ratio": [ratio(a) for a in range(1, 11)],
        "chain": [chain(a) for a in range(1, 11)],
    }

"""Different decoding orders on different message ranges."""

from collections import Counter
from itertools import combinations, product

from ..fiftyfive.turnboard import board, certificates


def sets(names):
    return [
        tuple(i for i, v in enumerate(names) if v == j) for j in range(max(names) + 1)
    ]


def replay(palette, J, G):
    for A in palette:
        assert len(A) == len(set(A)) and A
        assert all(not G[J[x]] >> J[y] & 1 for x, y in combinations(A, 2))


def cost(n, k):
    return n * k - k // 5


def table(left, right, palette, cover, k, offset, reverse):
    # The first decoded letter is drawn from left. The other
    # letter has k proper colours on right.
    names = {x: i for i, S in enumerate(palette) for x in S}
    assert sorted(names) == sorted(left)
    assert set(right.values()) == set(range(k))
    W = [*cover] * (k // 5) + palette * (k % 5)
    assert len(W) == cost(len(palette), k)
    E = {x: [] for x in left}
    for v, row in enumerate(W):
        for x in row:
            E[x].append(v + offset)
    assert all(len(entry) == len(set(entry)) == k for entry in E.values())
    result = {}
    for x in left:
        for y, c in right.items():
            ij = (y, x) if reverse else (x, y)
            result[ij] = E[x][c]
    return result, len(W)


def split(J, G, P, S, F, Q):
    # P = ordinary partition, S = exact fivefold cover on all
    # letters, F = disjoint classes taken out and Q on the rest.
    T = set(range(len(J)))
    A = set().union(*F)
    B = T - A
    assert (
        len(A) == sum(map(len, F))
        and set().union(*Q) == B
        and len(B) == sum(map(len, Q))
    )
    n, t = len(P), len(F)
    assert len(Q) == n - t and sum(map(len, P)) == len(T)
    m = Counter(tuple(c) for c in S)
    for K in F:
        assert m.pop(K) == 5
    R = list(m.elements())
    assert Counter(j for row in R for j in row) == Counter({j: 5 for j in B})
    replay(P + S + F + Q, J, G)
    z = {x: i for i, row in enumerate(F) for x in row}
    l = {x: i for i, row in enumerate(P) for x in row}
    left, p = table(T, z, P, S, t, 0, False)
    right, q = table(B, l, Q, R, n, p, True)
    assert not left.keys() & right.keys()
    X = left | right
    assert set(X) == set(product(T, repeat=2))
    loc = [[] for _ in range(p + q)]
    for ij, v in sorted(X.items()):
        loc[v].append(ij)

    def conflict(u, v):
        return u == v or G[J[u]] >> J[v] & 1

    late = []
    for i, group in enumerate(loc):
        assert group
        for (u, v), (x, y) in combinations(group, 2):
            assert not conflict(u, x) or not conflict(v, y)
            if u != x and conflict(u, x):
                late.append([i, [u, v], [x, y]])
    assert late and min(z[0] for z in late) >= p
    return {
        "peeled": t,
        "residual": n - t,
        "cost": p + q,
        "parts": [p, q],
        "uses": dict(sorted(Counter(map(len, loc)).items())),
        "pairs": len(X),
        "reverse": len(late),
        "witness": late[0],
    }


def common():
    _, G = board()
    D = certificates()
    J = D["joint_sites"]
    P = sets(D["support_names"])
    S = [tuple(row) for row, m in D["cover"] for _ in range(m)]
    return J, G, P, S


def original():
    J, G, P, S = common()
    A = [x for x in P if S.count(x) == 5]
    assert len(A) == 17
    return {
        "ordinary": cost(38, 38),
        "available": A,
        "splits": [
            split(J, G, P, S, A[:i], [z for z in P if z not in A[:i]])
            for i in [5, 10, 15, 17]
        ],
    }


SINGLE = [
    [0, 64],
    [2, 37, 72],
    [3, 19, 74],
    [4, 56, 71],
    [6, 24, 35, 43],
    [8, 55, 70],
    [10, 18, 26, 85],
    [12, 75],
    [13, 76],
    [14, 77],
    [15, 38, 78, 81],
    [16, 20, 79, 82],
    [21, 34, 40, 91],
    [23, 42, 66],
    [29, 86],
    [30, 87],
    [31, 88],
    [32, 89],
    [33, 41, 90],
    [39, 53],
    [45, 54],
    [48],
    [49],
    [50],
    [51],
    [52],
    [59, 68],
    [60],
    [61],
    [62],
    [63],
]

ORDINARY = [
    [28, 47, 58, 69],
    [1, 65],
    [11, 27, 46, 57, 80],
    [5, 73],
    [7, 25, 36, 83],
    [9, 17, 84],
    [22, 44, 67],
]

COVER = [
    [[1, 65], 4],
    [[1, 73], 1],
    [[5, 17, 22, 84], 1],
    [[5, 22, 36, 83], 1],
    [[5, 22, 44, 67], 3],
    [[7, 17, 25, 84], 3],
    [[7, 36, 83], 1],
    [[7, 44, 67], 1],
    [[9, 17, 25, 80, 83], 1],
    [[9, 25, 36, 83], 1],
    [[9, 73], 3],
    [[11, 27, 46, 57, 80], 2],
    [[11, 27, 80, 83], 1],
    [[11, 47, 58, 69, 80], 1],
    [[11, 73], 1],
    [[27, 36, 46, 57], 2],
    [[28, 47, 58, 69], 4],
    [[28, 84], 1],
    [[44, 65], 1],
    [[46, 57, 67], 1],
]


def obstruction(G, J, D):
    """Residual with fractional cost 14/5 would be triangle-free."""
    R = [sum(1 << j for j, y in enumerate(J) if G[x] >> y & 1) for x in J]
    levels = Counter()
    best = ()

    def extend(chosen, live, w):
        nonlocal best
        levels[w] += 1
        if w > sum(D[i] for i in best):
            best = chosen
        while live:
            bit = live & -live
            live ^= bit
            v = bit.bit_length() - 1
            if w + D[v] > 14:
                continue
            available = live
            for i in chosen:
                if R[v] >> i & 1:
                    available &= ~(R[i] & R[v])
            extend((*chosen, v), available, w + D[v])

    extend((), sum(1 << i for i, d in enumerate(D) if d), 0)
    assert not levels[14]
    return {"triangle_free": dict(sorted(levels.items())), "largest": best}


def full():
    J, G, _, _ = common()
    A = list(map(tuple, SINGLE))
    Q = list(map(tuple, ORDINARY))
    S = [tuple(row) for row, m in COVER for _ in range(m)] + A * 5
    D = certificates()["dual"]
    assert sum(D) == 189 and len(A) == 31 and len(Q) == 7
    assert len(S) == 189 and all(sum(D[v] for v in x) == 5 for x in S)
    return J, G, A + Q, S, A, Q


def tariff(t, m):
    return cost(38, t * m) + cost(38 - t, cost(38, m))


def run(times, inputs):
    result = original()
    J, G, P, S, A, _ = full()
    D = certificates()["dual"]
    proof = obstruction(G, J, D)
    # Changing the suffix multiplicity by 25 translates EVERY price
    # by 189^2. The two successive roundings have period 25.
    residue = []
    for m in range(1, 26):
        value, t = min((tariff(t, m), t) for t in range(32))
        assert value == tariff(30, m)
        assert tariff(0, m) - value == 6 * (m % 5)
        residue.append([m, t, value, (189**2 * m + 24) // 25])
    budget = [1, 38]
    direct = [1, 38]
    for n in range(2, 17):
        direct.append(cost(38, direct[-1]))
        budget.append(min(cost(38, budget[-1]), tariff(30, budget[-2])))
    result.update(
        {
            "obstruction": proof,
            "new": [split(J, G, P, S, A[:i], P[i:]) for i in (30, 31)],
            "residues": residue,
            "letters": [
                [j, v, u] for j, (v, u) in enumerate(zip(direct, budget, strict=True))
            ],
        }
    )
    return result

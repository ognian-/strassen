"""Equality transport around the four turns of the finite spiral."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, product

from ..fiftyfive.turnboard import bits, board, certificates, index, mask, point

LOCAL = (177, 454, 466)
CIRCUIT = (192, 206, 220, 234)


def windows(D, G):
    J = D["joint_sites"]
    V = [i for i, d in enumerate(D["dual"]) if d]
    P = D["support_names"]

    def turn(i, k, shift):
        x, y = point(J[i] + 1)
        for _ in range(k):
            x, y = -y, x
        return index(x, y + shift) - 1

    def misses(k, shift):
        return [
            (i, j)
            for i, j in combinations(V, 2)
            if G[J[i]] >> J[j] & 1 and not G[turn(i, k, shift)] >> turn(j, k, shift) & 1
        ]

    assert all(not misses(k, 0) for k in range(3))
    assert len(misses(3, 0)) == 45
    assert misses(3, 1) == [(17, 36), (17, 56), (17, 68)]
    blocks = []
    sites = []
    for k in range(4):
        H = {}
        for i in V:
            if k != 3 or i != 17:
                v = turn(i, k, int(k == 3))
                assert v not in H and 0 <= v < 625
                H[v] = i
        assert sum(D["dual"][i] for i in H.values()) == 189 - int(k == 3)
        B = [mask(v for v, i in H.items() if P[i] == c) for c in range(38)]
        assert all(w and all(not G[x] & w for x in bits(w)) for w in B)
        blocks.append(B)
        sites.append(mask(H))
    return blocks, sites


def components(B, S, free):
    U = {j: 1 << j for j in bits(S)}
    for row in B:
        for h in row:
            t = 0
            for i in bits(h & ~free):
                t |= U[i]
            for i in bits(t):
                U[i] = t
    return sorted(set(U.values()))


def neighbourhood(G):
    @lru_cache(None)
    def reach(t):
        m = 0
        for i in bits(t):
            m |= G[i]
        return m

    return reach


def obstruction(V, reach):
    """Find up to 40 pairwise incompatible equality blocks."""
    n = len(V)
    assert all(not reach(t) & t for t in V)
    h = [mask(j for j, p in enumerate(V) if reach(t) & p) for t in V]
    best = []

    def visit(A, B):
        nonlocal best
        if len(A) > len(best):
            best = A
        if len(best) == 40 or len(A) + B.bit_count() <= len(best):
            return
        order = []
        c = 0
        while B:
            c += 1
            q = B
            while q:
                bit = q & -q
                i = bit.bit_length() - 1
                order.append((c, i))
                B ^= bit
                q = (q ^ bit) & ~h[i]
        # At reverse step i the prefix has a colouring with c classes.
        B = mask(i for _, i in order)
        for c, i in reversed(order):
            if len(A) + c <= len(best) or len(best) == 40:
                return
            visit([*A, i], B & h[i])
            B ^= 1 << i

    visit([], (1 << n) - 1)
    K = [V[i] for i in best]
    assert all(reach(x) & y for x, y in combinations(K, 2))
    return K


def split(t, x, B):
    part = [[(v & t) for v in row if v & t] for row in B]
    return components(part, t, 1 << x)


def locked(B, G, reach, R):
    """Only original classes 9 and 27 can still contain shared site 177."""
    assert R >> 177 & 1 and not R & mask([454, 466])
    for j, c, v in [(0, 9, 466), (3, 27, 454)]:
        K = [w & ~R for w in B[j]]
        assert K[c] >> v & 1
        assert all(reach(x) & y for x, y in combinations(K, 2))
        assert [i for i, w in enumerate(K) if not w & G[177]] == [c]
    assert G[454] >> 466 & 1


def releases(B, S, G, reach):
    tight = []
    residual = []
    stats = Counter()
    for a, b in product(LOCAL, CIRCUIT):
        Q = (1 << a) | (1 << b)
        V = components(B, S, Q)
        K = obstruction(V, reach)
        assert len(K) >= 39
        tight.append([a, b, len(K)])
        for x in bits(S & ~Q):
            t = next((v for v in K if v >> x & 1), None)
            if t is None or t.bit_count() == 1:
                stats["same"] += 1
                continue
            if any(all(u == t or reach(w) & u for u in K) for w in split(t, x, B)):
                stats["part"] += 1
                continue
            R = Q | (1 << x)
            U = components(B, S, R)
            if len(obstruction(U, reach)) >= 39:
                stats["new"] += 1
                continue
            locked(B, G, reach, R)
            residual.append([a, b, x])
            stats["locked"] += 1
    assert sum(stats.values()) == 12 * (S.bit_count() - 2)
    return {"two": tight, "three": dict(stats), "forced": residual}


def paint(B, S, G):
    a, b = 177, 206
    V = components(B, S, mask([a, b]))
    names = {x: c for w, c in zip(V, PALETTE, strict=True) for x in bits(w)}
    assert set(names) == set(bits(S))
    assert set(names.values()) == set(range(39))
    assert all(names[x] != names[y] for x in names for y in bits(G[x] & S))
    return [a, b, len(V), len(set(names.values()))]


def run(times, inputs):
    _, G = board()
    D = certificates()
    B, A = windows(D, G)
    S = A[0] | A[1] | A[2] | A[3]
    assert S.bit_count() == 288
    reach = neighbourhood(G)
    bad = [t for t in components(B, S, 0) if reach(t) & t]
    inner = [
        [(i, j) for i, j in combinations(bits(t), 2) if G[i] >> j & 1] for t in bad
    ]
    assert {edge for row in inner for edge in row} == {
        (454, 466),
        (178, 234),
        (192, 393),
        (393, 560),
        (467, 560),
    }
    for j, x, y in [
        (0, 177, 466),
        (3, 177, 454),
        (1, 192, 206),
        (2, 206, 220),
        (3, 220, 234),
        (0, 178, 192),
        (0, 192, 560),
        (0, 234, 393),
        (0, 234, 467),
    ]:
        assert any(w >> x & 1 and w >> y & 1 for w in B[j])
    return {
        "sites": S.bit_count(),
        "edges": sum((G[x] & S).bit_count() for x in bits(S)) // 2,
        "overlap": [(u & v).bit_count() for u, v in zip(A, A[1:] + A[:1], strict=True)],
        "forced_edges": inner,
        "two_paid": paint(B, S, G),
        "lower": releases(B, S, G, reach),
    }


PALETTE = [
    34,
    0,
    17,
    12,
    29,
    38,
    28,
    14,
    33,
    13,
    32,
    15,
    38,
    17,
    3,
    15,
    29,
    1,
    22,
    19,
    13,
    1,
    22,
    12,
    35,
    31,
    24,
    37,
    36,
    35,
    34,
    33,
    32,
    31,
    5,
    8,
    31,
    12,
    18,
    29,
    25,
    36,
    26,
    18,
    25,
    38,
    21,
    23,
    2,
    31,
    35,
    30,
    36,
    19,
    6,
    20,
    11,
    28,
    33,
    38,
    29,
    28,
    27,
    26,
    25,
    24,
    23,
    22,
    21,
    20,
    35,
    3,
    19,
    26,
    22,
    23,
    37,
    34,
    24,
    33,
    36,
    30,
    16,
    24,
    4,
    6,
    11,
    14,
    21,
    5,
    37,
    16,
    14,
    32,
    25,
    23,
    15,
    18,
    20,
    17,
    16,
    15,
    14,
    13,
    12,
    11,
    4,
    11,
    9,
    10,
    27,
    16,
    21,
    5,
    27,
    9,
    13,
    8,
    32,
    17,
    8,
    3,
    7,
    34,
    2,
    4,
    7,
    2,
    1,
    0,
    6,
    5,
    4,
]

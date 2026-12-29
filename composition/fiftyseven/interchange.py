"""Directed paths with named lap occurrences, a retained equality, and an erased mark."""

from collections import Counter
from itertools import accumulate, pairwise, permutations, product
from math import comb, gcd, lcm

from ..fiftyfive.peripheral import canonical, motion
from ..fortyseven.common import get
from .sixturns import loops, record

REQUIRES = ("sixturns",)


def units(m):
    return [k for k in range(m) if gcd(k, m) == 1]


def path(m, g):
    assert g in units(m)
    vertices = [(i, i * g % m) for i in range(m + 1)]
    assert len({q for _, q in vertices[:-1]}) == m and vertices[-1][1] == 0
    return list(pairwise(vertices))


def compose(X, Y):
    # Each edge carries the addresses of its successive enclosing occurrences.
    return [x + y for x in X for y in Y]


def joins(L):
    fragments = [[(key, j) for j in (0, 1)] for key in L]
    edges = [tuple(e) for e in fragments]
    # The terminal point and the next origin are separate copies until glued.
    for i in range(1, len(fragments)):
        fragments[i][0] = fragments[i - 1][1]
    assert len({v for g in fragments for v in g}) == len(edges) + 1
    return fragments[0][0], fragments[-1][1]


def shuffle(a, b, c):
    T = [(i, t) for i in range(c) for t in (0, 1)]
    target = sorted(T, key=lambda it: it[1])
    U = T.copy()
    X = []
    for j, k in enumerate(target):
        h = U.index(k)
        while h > j:
            X.append(h)
            U[h - 1], U[h] = U[h], U[h - 1]
            h -= 1
    assert target == U and len(X) == comb(c, 2)
    return X, T, U, a * b * len(X)


def frames(c):
    g, A, B, price = shuffle(2, 1, c)
    W = canonical(2 * c)
    H = [motion(w, g) for w in W]
    inv = [-x for x in g[::-1]]
    assert all(motion(v, inv) == w for v, w in zip(H, W, strict=True))
    assert motion(tuple(range(1, 2 * c + 1)), g) == tuple(range(1, 2 * c + 1))
    # Reverse the order of edge occurrences in both layouts and mirror signs.
    rev = [-(2 * c - i) for i in g]
    Z = A[::-1]
    for i in rev:
        Z[-i - 1], Z[-i] = Z[-i], Z[-i - 1]
    assert Z == B[::-1]
    assert all(
        motion(w, rev)
        == tuple(2 * c + 1 - x if x > 0 else -2 * c - 1 - x for x in reversed(h))
        for w, h in zip(W[::-1], H, strict=True)
    )
    H2 = [motion(v, g[::-1]) for v in H]
    assert (tuple(H2) == W) == (c == 1)
    return [c, g, price, H, H2]


def dates(x, N):
    return tuple(s // N for s in accumulate(x))


def forward(a, b, c):
    C = units(c)
    A = units(a)
    B = units(b)
    N = lcm(a, b, c)
    d = Counter()
    examples = {}
    n = 0
    for size in (a, b, c):
        for z in units(size):
            assert len(path(size, z)) == size
    # Both sides of the equality gate are real translations on the same board.
    gate = [[u, v, (u - v) * (N // c) % N] for u, v in product(C, repeat=2)]
    valid = [(u, v) for u, v, z in gate if z == 0]
    assert valid == list(zip(C, C, strict=True))
    w, t, h, price = shuffle(a, b, c)
    for Y in product(product(A, B), repeat=c):
        z = [[[r * (N // a)] * a, [s * (N // b)] * b] for r, s in Y]
        L = [v for i, j in t for v in z[i][j]]
        R = [v for i, j in h for v in z[i][j]]
        left, right = dates(L, N), dates(R, N)
        assert left[-1] == right[-1]
        for x, V in ((L, left), (R, right)):
            # An identity step on the one-edge path contributes zero.
            Z = dates([(-v) % N for v in x[::-1]], N)
            totals = [0, *V]
            count = 0
            for i, v in enumerate(x[::-1], 1):
                count += int(bool(v))
                assert Z[i - 1] == count + totals[-1 - i] - V[-1]
        j = next(
            (k for k, (x, y) in enumerate(zip(left, right, strict=True), 1) if x != y),
            0,
        )
        d[j] += len(C)
        examples.setdefault(j, [Y, left, right])
        n += 1
    # Distinct states just before A_c on the two allowed reading orders.
    buffer = [len(set(product(C, product(V, repeat=c - 1)))) for V in (B, A)]
    fresh = n * len(gate)
    equal = n * len(valid)
    assert fresh - n * sum(z != 0 for u, v, z in gate) == equal
    assert buffer == [len(C) * len(V) ** (c - 1) for V in (B, A)]
    return {
        "size": [c, a, b],
        "grid": N,
        "gate": gate,
        "names": [fresh, equal],
        "copies": buffer,
        "moves": [w, price],
        "first_change": sorted(d.items()),
        "examples": sorted(examples.items()),
    }


def bitgroups(t):
    return [[list(w), n] for w, n in sorted(t.items())]


def reveal(n):
    P, rows = loops(n)
    groups = [[Counter(), Counter()] for _ in range(7)]
    aggregate = [Counter(), Counter()]
    truth = [[Counter(), Counter()] for _ in range(6)]
    for v in rows:
        if v[0] * 2 > P:
            continue
        # The same 7-vertex appears with opposite signs in 35 and 77.
        q = (-(v[2] % (7)) * pow(P // 7, -1, 7)) % 7
        r = v[3] * pow(P // 7, -1, 7) % 7
        assert q == r and q
        for i, j in enumerate((2, 3)):
            hist = record(P, v)
            Y = hist[1 << (j - 1)], hist[(1 << (j - 1)) | 1]
            groups[q][i][Y] += 1
            aggregate[i][Y] += 1
            truth[q - 1][i][Y[0]] += 1
    splits = []
    for u in range(1, 32):
        S = [
            sum((truth[i][h] for i in range(5) if u >> i & 1), Counter())
            for h in range(2)
        ]
        if S[0] != S[1]:
            splits.append([u, S[0][1], S[1][1]])
    cuts = [[Z[0][1], Z[1][1]] for Z in truth]
    signs = [
        list(map(sum, zip(*cuts[:3], strict=True))),
        list(map(sum, zip(*cuts[3:], strict=True))),
    ]
    # Compare every possible choice of two of the four future labels and
    # all 24 chronological orders, keeping the sixth edge last when present.
    compare = []
    for case in range(3):
        U = []
        for perm in permutations(range(1, 5)):
            summary = Counter()
            for v in rows:
                if v[0] * 2 > P:
                    continue
                q = (-(v[2] % 7) * pow(P // 7, -1, 7)) % 7
                key = (0, int(q > 3), q)[case]
                s = [v[0], *(v[j] for j in perm), *v[5:]]
                summary[key, dates(s, P)] += 1
            U.append(summary)
        compare.append(
            [
                len({tuple(sorted(prefix_table(row, j).items())) for row in U})
                for j in range(1, n + 1)
            ]
        )
    return {
        "size": n,
        "aggregate": [bitgroups(X) for X in aggregate],
        "conditional": cuts,
        "sign": signs,
        "separating": splits,
        "all_dates": compare,
    }


def prefix_table(row, j):
    T = Counter()
    for (v, w), count in row.items():
        T[v, w[:j]] += count
    return T


def run(times, inputs):
    z = get("sixturns", inputs)
    counts = []
    one = [()]
    for a, b, c in product(range(1, 7), repeat=3):
        A, B, C = [[((i, x),) for i in range(x)] for x in (a, b, c)]
        B = [((i, b, "B"),) for i in range(b)]
        assert compose(A, one) == compose(one, A) == A
        assert compose(compose(A, B), C) == compose(A, compose(B, C))
        assert compose(A + B, C) == compose(A, C) + compose(B, C)
        Y = compose(C, A + B)
        Z = compose(C, A) + compose(C, B)
        joins(Y)
        assert sorted(Y) == sorted(Z) and len(Y) == c * (a + b)
        assert next(
            (i for i, (r, s) in enumerate(zip(Y, Z, strict=True), 1) if r != s), 0
        ) == (a + 1 if c > 1 else 0)
        u, v, w = [len(units(x)) for x in (a, b, c)]
        counts.append(
            [
                a,
                b,
                c,
                u * v**a * w ** (a * b),
                u * v * w ** (a + b),
                w * (u * v) ** c,
                w * w * (u * v) ** c,
            ]
        )
    cases = [
        forward(*w)
        for w in (
            (2, 1, 3),
            (1, 1, 3),
            (3, 2, 4),
            (2, 3, 4),
            (3, 4, 3),
            (4, 5, 3),
            (1, 3, 5),
            (2, 1, 6),
        )
    ]
    V = [reveal(n) for n in (5, 6)]
    for t, b in zip(V, z[1::2], strict=True):
        assert (
            sum(u[0] for u in t["conditional"])
            == sum(u[1] for u in t["conditional"])
            == b["tied"]["given_15"][0][0][1]
        )
    return {
        "symbolic": counts,
        "frames": [frames(c) for c in range(1, 7)],
        "positive": cases,
        "visit": V,
    }

"""LVI. Charge each common incident group with its crossings retained."""

from collections import Counter
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyfive.offtarget import TWO
from ..fiftyfour import opposite
from ..fiftythree import tradeoff
from .leafprice import center

TESTS = [*opposite.maps(), *tradeoff.maps()[1:]]


def long(C):
    x = [1, 2, 4, 8]
    for t in C:
        x[t // 4] ^= 1 << (t % 4)
    a, b, c, d = x

    def r(x, y):
        return bool(x) + int(bool(y and y != x))

    return r(a + 16 * c, b + 16 * d), r(a + 16 * b, c + 16 * d)


def test(C, incoming, out):
    v = sum(t % 5 == 0 for t in C)
    e = len(C) + incoming + out
    if len(C) + max(incoming, out) <= 1 or e > 4 or e == v:
        return False
    a, b = long(C)
    l = a if out < incoming else b if out > incoming else max(a, b)
    return 7 * (l - min(incoming, out)) + 6 * e - 24 <= 5


def sats(i, j):
    if not (i + j):
        return [()]
    if max(i, j) > 2:
        return []
    lines = []
    for common in range(min(i, j) + 1):
        for shared in combinations_with_replacement(
            product(range(16), repeat=2), common
        ):
            for each in combinations_with_replacement(range(16), i - common):
                for other in combinations_with_replacement(range(16), j - common):
                    lines.append(
                        tuple(
                            sorted(
                                [((x,), (y,)) for x, y in shared]
                                + [((x,), ()) for x in each]
                                + [((), (y,)) for y in other]
                            )
                        )
                    )
    if max(i, j) > 1:
        for x in combinations(range(16), i):
            for y in combinations(range(16), j):
                lines.append(((x, y),))
    return lines


def perms():
    for rev, k in product(range(2), range(4)):
        g = [(i // 2 + 2 * (i % 2) if rev else i) ^ k for i in range(4)]
        p = [4 * g[t // 4] + g[t % 4] for t in range(16)]
        yield rev, p


def relabel(G, rev, p):
    C, B, h = G

    def f(L):
        return tuple(sorted(p[t] for t in L))

    return (
        f(C),
        tuple(sorted((f(y), f(x)) if rev else (f(x), f(y)) for x, y in B)),
        f(h),
    )


GAUGES = tuple(perms())


def forms():
    out = {}
    seen = set()
    for i, j in product(range(3), repeat=2):
        Q = sats(i, j)
        for k in range(5 - i - j):
            for C in combinations(range(16), k):
                if not test(C, i, j):
                    continue
                for B in Q:
                    for h in [()] + (
                        [(i * 5,) for i in range(4)]
                        if len(B) == 1 and all(t % 5 == 0 for t in C)
                        else []
                    ):
                        if (
                            len(B) == 1
                            and (h or max(i, j) > 1)
                            and (any(t % 5 for t in C) or not test(h, j, i))
                        ):
                            continue
                        G = C, B, h
                        if G not in seen:
                            orbit = [relabel(G, *t) for t in GAUGES]
                            seen.update(orbit)
                            out[min(orbit)] = (
                                1 + len(B),
                                i + j + k + len(h),
                                k + i + j,
                            )
    return out


def cells(G):
    C, B, h = G
    return (
        [(0, 0, t) for t in C]
        + [(1, 1, t) for t in h]
        + [
            (i, j, v)
            for k, (x, y) in enumerate(B, 1)
            for i, j, Z in ((0, k, x), (k, 0, y))
            for v in Z
        ]
    )


def serialize(G):
    out = []
    for L, P, Q in TESTS:
        for M in (P @ L, L @ Q, P @ L @ Q):
            out.extend(
                [
                    M.shape[1],
                    M.shape[2],
                    *((M % 2) @ (1 << np.arange(M.shape[2]))).ravel(),
                ]
            )
    for g, (n, e, k) in G.items():
        out.extend([n, e])
        for t in cells(g):
            out.extend(t)
    return " ".join(map(str, out))


def tariffs():
    panels = [tradeoff.panel(t) for t in TESTS]
    checks = []
    for _, g in tradeoff.orientations():
        indices = (
            [sum(1 << g[i] for i in range(4) if j >> i & 1) - 1 for j in range(1, 16)]
            + [15]
            + [16 + i for i in g]
        )
        checks.extend(np.array(panels)[:, indices])
    costs = np.array(checks)
    weights = []
    for coeff in TWO:
        for _, b in GAUGES:
            W = np.zeros(72, dtype=np.int64)
            for x, v in coeff.items():
                y, z = divmod(x, 9)
                composed = [GAUGES[y][1][i] for i in b]
                t = next(i for i, (_, p) in enumerate(GAUGES) if p == composed)
                W[9 * t + z] = v
            weights.append(W)
    weights.extend(
        np.tile(W, 8)
        for W in (
            [*opposite.WEIGHTS, 0, 0, 0],
            [10, 0, 0, 0, 0, 0, 17, 2, 14],
            [2, 0, 0, 0, 0, 0, 3, 0, 2],
        )
    )
    return costs, np.array(weights)


def measured(forms0):
    with TemporaryDirectory() as d:
        path = Path(d) / "scores"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).with_name("_hubprice.cpp"),
                "-o",
                path,
            ]
        )
        raw = check_output([path], text=True, input=serialize(forms0))
    return np.fromstring(raw, sep=" ", dtype=int).reshape(len(forms0), 72)


def screen(G, A, costs, weights):
    charges = weights @ costs
    a = charges[:, :15].max(1)
    b = charges[:, 15]
    delta = 2 * b - 6 * a
    assert (charges[:, 16:] >= (4 * a - b)[:, None]).all()
    n, e, _ = np.array(list(G.values())).T
    local = A @ weights.T - n[:, None] * b + e[:, None] * delta
    return {
        D: np.flatnonzero(
            np.max(local - ((D - 6) * a + (7 - D) * delta), axis=1) <= 0
        ).tolist()
        for D in (4, 5)
    }


# Distinct oriented weight vectors for the 14-group remainder. Coefficients
# are integer multiples of each pricing unit, independently normalized below.
EXTRA = [
    {0: 3, 1: 1, 6: 3, 15: 3, 36: 3, 53: 4, 66: 4},
    {0: 9, 1: 7, 6: 9, 12: 8, 15: 9, 17: 4, 30: 8, 35: 4, 36: 9, 44: 4, 53: 4},
    {
        0: 5,
        1: 2,
        2: 4,
        5: 2,
        6: 6,
        12: 8,
        13: 2,
        15: 2,
        17: 4,
        35: 2,
        36: 5,
        44: 2,
        66: 4,
    },
    {0: 9, 1: 7, 6: 9, 8: 4, 15: 9, 17: 4, 21: 8, 30: 8, 36: 9, 53: 4, 71: 4},
    {
        0: 5,
        1: 2,
        2: 4,
        6: 2,
        15: 6,
        17: 2,
        21: 4,
        23: 2,
        30: 8,
        31: 2,
        36: 5,
        53: 2,
        71: 4,
    },
    {0: 1, 1: 1, 3: 1, 12: 1, 21: 1, 30: 1, 36: 1},
    {0: 1, 1: 1, 12: 1, 21: 1, 30: 1, 36: 1, 39: 1},
    {
        0: 21,
        2: 44,
        3: 14,
        4: 3,
        12: 14,
        13: 3,
        21: 30,
        22: 7,
        23: 4,
        31: 7,
        32: 4,
        36: 21,
        53: 8,
        66: 30,
        71: 8,
    },
]


def rank(matrix):
    assert matrix.shape[1] <= 64
    rows = (matrix % 2).astype(np.uint64) @ (
        np.uint64(1) << np.arange(matrix.shape[1], dtype=np.uint64)
    )
    pivots = {}
    for x0 in rows:
        x = int(x0)
        while x:
            t = x.bit_length()
            if t not in pivots:
                pivots[t] = x
                break
            x ^= pivots[t]
    return len(pivots)


def probes(G):
    n = 2 * (len(G[1]) + 1)
    for rev, b in GAUGES:
        changed = cells(relabel(G, rev, b))
        for L, P, Q in TESTS:
            A = np.kron(
                np.eye(n // 2, dtype=int), np.block([[L[0], L[1]], [L[2], L[3]]])
            )
            for i, j, z in changed:
                u, v = divmod(z // 4, 2)
                a = (2 * i + u) * L.shape[1]
                b0 = (2 * j + v) * L.shape[2]
                A[a : a + L.shape[1], b0 : b0 + L.shape[2]] ^= L[z % 4]
            B = np.kron(np.eye(n, dtype=int), P)
            C = np.kron(np.eye(n, dtype=int), Q)
            yield A, B, C, L.shape[1], L.shape[2], rev, b[0] // 4


def descended(model, I, J):
    A, B, C, p, q, rev, b = model
    if rev:
        I, J = J, I
    I = tuple(x ^ (b >> 1) for x in I)
    J = tuple(x ^ (b & 1) for x in J)
    U = A[:, [x * q + i for x in J for i in range(q)]]
    V = A[[x * p + i for x in I for i in range(p)], :]
    assert not V[:, [x * q + i for x in J for i in range(q)]].any()
    # If preferred, use annihilator bases on the two sides. This is the
    # equivalent bordered rank difference without either nullspace.
    S = B @ A
    T = A @ C
    L = np.vstack([S, V])
    R = np.hstack([T, U])
    Z = np.block(
        [[S @ C, B @ U], [V @ C, np.zeros((V.shape[0], U.shape[1]), dtype=int)]]
    )
    return rank(L) - rank(V) + rank(R) - rank(U) - rank(Z)


PROFILES = [x + 16 * i for i in [0, 1, 2, 4, 3] for x in range(16)]


def family():
    """Pivot input 1. Keep three local coefficients and every exterior support."""
    for index in TWO[0]:
        rev, g = list(tradeoff.orientations())[index // 9]
        L, P, Q = TESTS[index % 9]
        H = L[list(g)] % 2
        if rev:
            H, P, Q = H.transpose((0, 2, 1)), Q.T, P.T
        N = len(H[0])
        eye = np.eye(N, dtype=int)
        Z = np.zeros_like(eye)
        E = np.block([[H[0], H[1]], [H[2], H[3]]])
        C = [center(H, P, Q, c) for c in range(4)]
        bases = []
        for l, r in [(0, 3), (2, 1), (0, 1)]:
            p = P if l == 0 else eye
            q = Q if r == 1 else eye
            ep = np.kron(np.eye(2, dtype=int), p)
            eq = np.kron(np.eye(2, dtype=int), q)
            # For a block triangular matrix the off-diagonal gain is the
            # rank from the right kernel below to the left cokernel above.
            K = (eq @ tradeoff.kernel(ep @ E @ eq).T) % 2
            modes = [(v[r] @ tradeoff.kernel(v[l] @ v[4] @ v[r]).T) % 2 for v in C]
            A, B = K[:N], K[N:]
            bases.append(
                (
                    np.kron(np.eye(3, dtype=int), p),
                    np.kron(np.eye(3, dtype=int), q),
                    np.vstack([p @ H[3], np.zeros((2 * len(p), N), dtype=int)]),
                    [*modes, A, B, A ^ B],
                )
            )
        for s in [2, 3]:
            for t in range(8):
                A = np.block(
                    [
                        [H[2] ^ (t & 1) * H[3], ((t >> 1) & 1) * H[3], (t >> 2) * H[3]],
                        [H[s], H[0], H[1]],
                        [Z, H[2], H[3]],
                    ]
                )
                out = np.zeros(len(PROFILES), dtype=int)
                for i, (p, q, Y, modes) in enumerate(bases):
                    G = p @ A @ q
                    K = tradeoff.kernel(G.T)
                    x = (K @ Y) % 2
                    columns = [x @ M for M in modes]
                    signs = 1 if i < 2 else -1
                    out += signs * (G.shape[0] - len(K))
                    if x.any():
                        # Represent the projected columns by bits. Only five row
                        # spaces are possible for support on the intact family.
                        assert len(K) < 63
                        vec = []
                        for z in columns:
                            v = (1 << np.arange(len(K))) @ (z % 2)
                            vec.append(set(v) - {0})
                        for j, b in enumerate(PROFILES):
                            piv = {}
                            for u, v in enumerate(vec):
                                if b >> u & 1:
                                    for a in v:
                                        x0 = int(a)
                                        while x0:
                                            k = x0.bit_length()
                                            if k in piv:
                                                x0 ^= piv[k]
                                            else:
                                                piv[k] = x0
                                                break
                            out[j] += signs * len(piv)
                yield out


def run(times, inputs):
    G = forms()
    groups = list(G)
    A = measured(G)
    costs, weights = tariffs()
    results = screen(G, A, costs, weights)
    assert not results[4] and len(results[5]) == 14
    S = results[5]
    extra = np.array([[row.get(i, 0) for i in range(72)] for row in EXTRA])
    n, e, _ = np.array([G[groups[i]] for i in S]).T
    X = extra @ costs
    a = X[:, :15].max(1)
    f = 4 * a - X[:, 15]
    assert (X[:, 16:] >= f[:, None]).all()
    required = A[S] @ extra.T + (4 + n[:, None] - 2 * e[:, None]) * f
    cap = (4 * n[:, None] + 3 - 2 * e[:, None]) * a
    remainder = [
        groups[i] for i, d in zip(S, (required - cap).max(1), strict=True) if d <= 0
    ]
    wings = [
        ((0,), (((), (6,)),), ()),
        ((0,), (((), (6,)),), (15,)),
        ((0, 5), (((), (2,)),), ()),
        ((0, 5), (((), (3,)),), ()),
    ]
    assert sorted(remainder) == wings
    prices = []
    for group, I, which in [(wings[0], (0,), 1), (wings[1], (0, 3), 0)]:
        models = list(probes(group))
        price = sum(w * descended(models[i], I, I) for i, w in TWO[which].items())
        prices.append(price)
    assert prices == [154, 44]
    Z = np.array(list(family())).reshape(7, 2, 8, len(PROFILES))
    L = (np.array(list(TWO[0].values())) @ Z.reshape(7, -1)).reshape(
        2, 8, len(PROFILES)
    )
    assert L.min() > 160
    return {
        "count": len(G),
        "groups": sorted(Counter(G.values()).items()),
        "primary": {str(k): [cells(groups[j]) for j in v] for k, v in results.items()},
        "extra": (required - cap).tolist(),
        "secondary": [cells(g) for g in wings],
        "pivots": prices,
        "support_min": L.min(2).tolist(),
        "support_max": L.max(2).tolist(),
        "excess_hist": sorted(Counter(map(int, L.ravel() - 160)).items()),
    }

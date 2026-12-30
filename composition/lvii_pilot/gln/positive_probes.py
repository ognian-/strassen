"""Positive rank witnesses in the global Gaussian model.

Keep signed occurrences, including repeats, until replacing each minus by
a specific order-two character. All conjugates are forced from base lists.
"""

from collections import Counter
from itertools import product

from .conjugate import ZERO, D, E, L, O, R, W, Words, X, Y, Z, var
from .thin import cofactors

XI, ETA = var(6), var(7)


class Twists(Words):
    def __init__(self):
        # The first eight coordinates are infinite.  delta,e,o have orders 2,2,3.
        super().__init__(3)

    def add(self, *keys):
        t = tuple(map(sum, zip(*keys, strict=True)))
        return t[:8] + (t[8] % 2, t[9] % 2, t[10] % 3)

    def sigma(self, g):
        x, y, z, w, l, r, xi, eta, d, e, o = g
        return self.add(
            (l + xi - x, r + eta - y, l - z, r - w, l, r, xi, eta, d, d + e, o)
        )


G = Twists()
add = G.add
M = add(L, R)


def inv(key):
    return G.power(key, -1)


def lift(*factors):
    # Factors are signed slot lists (key, sign). A bare word is a singleton.
    terms = [[(x, 1)] if isinstance(x, tuple) else x for x in factors]
    return [
        add(*(k for k, _ in row), E if sum(s < 0 for _, s in row) % 2 else ZERO)
        for row in product(*terms)
    ]


def sub(x, y):
    return [(x, 1), (y, -1)]


def opposite(xs):
    return G.twist(xs, E)


def inputs(size):
    if size == (5, 5):
        p = lift(M, X, sub(Z, ZERO), sub(Y, W))
        q = lift(M, Y, sub(Z, X), sub(W, ZERO))
        return [(G.twist([e] + p, D), G.twist([e] + q, inv(D))) for e in (ZERO, E)]
    if size in {(2, 8), (4, 9)}:
        z = inv(XI)
        u = lift(M, inv(D), sub(Z, X), Y, sub(W, ZERO))
        j = lift(M, inv(D), X, inv(z), sub(ZERO, Z), sub(W, Y))
        output = []
        for e in (ZERO, E):
            a = G.twist([ZERO, add(e, z)], D)
            b = G.twist(u, e) + j
            if size == (4, 9):
                a += G.twist(a, E, O)
                m = b.pop()
                b += [add(m, E, O), add(m, E, O, O)]
            output.append((a, b))
        return output
    assert size in {(3, 6), (4, 4)}
    t = lift(D, L, Z, sub(ZERO, X))
    s = lift(sub(W, Y), inv(D), inv(L))
    if size == (3, 6):
        f = [ZERO]
        j = lift(sub(Z, X), W, sub(Y, ZERO))
    else:
        f = lift(D, ETA, sub(ZERO, Y))
        j = lift(sub(X, Z), W, inv(D), inv(ETA))
    return [
        (G.twist(f + G.twist(t, e), D), G.twist(G.twist(j, e) + s, M, inv(D)))
        for e in (ZERO, E)
    ]


def expected(size):
    scalar = [M] if size != (4, 9) else [M, add(M, E, O)]
    out = []
    for v in cofactors():
        c = Counter()
        for k, sign in v.items():
            for a in scalar:
                x = add(a, k + (0,) * 7)
                c[x] += sign
                c[add(x, E)] -= sign
        out.append(c)
    return out


def check(size, pad_a=0, pad_b=0):
    a0, b0 = size
    pairs = inputs(size)
    for a, b in pairs:
        assert (len(a), len(b)) == size
        a += [ZERO, E] * pad_a
        b += [ZERO, E] * pad_b
    v, w = G.compare(pairs)
    changed = []
    for x, y, goal in zip(v, w, expected(size), strict=True):
        diff = Counter(x)
        diff.subtract(y)
        assert diff == goal
        changed.append((+diff).total())
    return {
        "seed": size,
        "ranks": [a0 + 2 * pad_a, b0 + 2 * pad_b],
        "changed": changed,
        "readings": [4 * len(v[0])] * 3,
        "changed_base": [(Counter(x) - Counter(y)).total() for x, y in zip(*pairs)],
    }


def run():
    assert all(G.sigma(G.sigma(var(i))) == var(i) for i in range(11))
    assert G.sigma(XI) == add(XI, X) and G.sigma(ETA) == add(ETA, Y)
    assert G.sigma(M) == add(M, X, Y, Z, W)
    return {
        "cofactor_norms": [sum(abs(i) for i in v.values()) for v in cofactors()],
        "checks": [
            check(seed, a, b)
            for seed in [(2, 8), (3, 6), (4, 4), (4, 9), (5, 5)]
            for a, b in [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (2, 3)]
        ],
    }

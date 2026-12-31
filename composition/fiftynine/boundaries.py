"""Independent choices of local reversal gaps implemented by one positive word."""

from itertools import product
from math import gcd, lcm, prod

from ._edge import I, alphabet, defects, determinant, pos_witness, times


def power(M, j, d):
    assert j >= 0
    S = I
    while j:
        if j & 1:
            S = tuple(x % d for x in times(S, M))
        M = tuple(x % d for x in times(M, M))
        j >>= 1
    return S


def table(L, levels):
    choices = []
    for p, e, f in defects(L):
        V = pos_witness(L, p, e, f)
        if V is None:
            continue
        k = levels[p]
        n = min(f, k - e - V["h"])
        if n > 0:
            choices.append((p, k, n, V))
    assert choices
    mod = prod(p**k for p, k, _, _ in choices)
    H = alphabet(L)
    order = lcm(
        *((p * p - p) * (p * p - 1) * p ** (4 * (k - 1)) for p, k, _, _ in choices)
    )

    def mul(X, Y):
        return tuple(v % mod for v in times(X, Y))

    def join(X, Y):
        # Forward, reverse, length, number of +, number of -.
        return (
            mul(X[0], Y[0]),
            mul(Y[1], X[1]),
            *(u + v for u, v in zip(X[2:], Y[2:], strict=True)),
        )

    def repeat(X, n):
        return (power(X[0], n, mod), power(X[1], n, mod), *(n * u for u in X[2:]))

    def inv(X):
        return repeat(X, order - 1)

    def single(s):
        return H[s], H[s], 1, int(s == 1), int(s == -1)

    def flip(X):
        return (X[1], X[0], *X[2:])

    def comm(X, Y):
        return join(join(X, Y), join(inv(X), inv(Y)))

    def local(P, p, k):
        a, b, c, d = P
        z = (a - 1, b, c, d - 1)
        g = gcd(*z)
        if not g:
            return 2 * k
        q = p**k
        # P is known modulo q. The integer representative has the
        # same local cokernel even if det(P-I) vanishes by accident.
        count = gcd(q, g) * gcd(q, determinant(z) // g)
        r = 0
        while count % p == 0:
            count //= p
            r += 1
        assert count == 1
        return r

    base = []
    menu = []
    for p, k, n, D in choices:
        u = single(D["r"])
        K = join(inv(u), single(-D["r"]))
        T = join(join(K, u), inv(K))
        W = join(comm(u, T), repeat(comm(u, K), D["m"]))
        # Repetition by a unit preserves the valuation of the defect
        # at p, and at every other specified prime this gives identity.
        factor = prod(t**k0 for t, k0, n0, V in choices if t != p)
        W = repeat(W, factor)
        G = {}
        for i in range(n + 1):
            X = repeat(W, p ** (k - D["e"] - D["h"] - i))
            G[i] = X
            G[-i] = flip(X)
        menu.append(G)
        base.append([p, k, n, D["e"], D["h"], D["r"], D["m"]])
    rows = []
    for requested in product(*(sorted(d) for d in menu)):
        X = (I, I, 0, 0, 0)
        for group, r in zip(menu, requested, strict=True):
            X = join(X, group[r])
        actual = [(local(X[0], p, k), local(X[1], p, k)) for p, k, n, V in choices]
        assert [x - y for x, y in actual] == list(requested)
        assert X[3] + X[4] == X[2]
        rows.append([requested, X, actual])
    return {"link": L, "menu": base, "order": order, "modulus": mod, "rows": rows}


def run(times=None, inputs=None):
    return [
        table((5, -17, 8, -27), {5: 3, 13: 2, 17: 3}),
        table((1, -21, 2, -41), {5: 5, 17: 4}),
        table((5, -16, 11, -35), {5: 3, 13: 2}),
    ]

"""Right-translation kernels on Work 65 matrices with left marks at finite precision."""

from itertools import combinations, permutations, product
from math import gcd


def finite_control():
    G = tuple(permutations(range(3)))

    def mul(g, h):
        return tuple(h[k] for k in g)

    stabilizers = [{u for u in G if mul(g, u)[2] == g[2]} for g in G]
    assert set.intersection(*stabilizers) == {G[0]}
    assert {len(s) for s in stabilizers} == {2}
    assert {(g, h) for g, h in product(G, repeat=2) if g[2] == h[2]} == {
        (g, h)
        for g, h in product(G, repeat=2)
        if all(mul(g, u)[2] == mul(h, u)[2] for u in G)
    }
    sizes = {
        len(set.intersection(stabilizers[i], stabilizers[j]))
        for i, j in combinations(range(6), 2)
    }
    assert sizes == {1, 2}
    return [len(G), len(stabilizers[0]), len(set.intersection(*stabilizers))]


def stable(x, r, n, marked=False):
    a, b, c, d = x
    v, w = (r * a + c) % n, (r * b + d) % n
    return (v - r * w) % n == 0 and (not marked or w in (1, n - 1))


def kernel(N, kind):
    # Include the horizontal parameter r=0, forcing c=0.  When the row itself
    # is retained at that mark, d=1 because d=1 mod 4.
    M = 2**N
    K = []
    for a in range(1, M, 4) if not kind else (1,):
        d = pow(a, -1, M)
        for b in range(0, M, 2):
            x = (a, b, 0, d)
            if stable(x, 2, M, kind == 2) and (kind or stable(x, -2, M)):
                K.append(x)
    return K


def verify(N):
    M = 2**N
    R = []
    for k in range(3):
        K = kernel(N, k)
        assert all(stable(x, r, M, k == 2) for x in K for r in range(0, M, 2))
        L = gcd(M, *(gcd(a - 1, b, c, d - 1) for a, b, c, d in K))
        prec = L.bit_length() - 1
        if k:
            assert prec == max(1, N - (3 - k))
        else:
            assert prec == max(1, 2 if N >= 4 else 0, N - 3)
        R.append([prec, len(K)])
    return R


def adversary(n, kind):
    N = n + (3 - kind) if kind else n + (2 if n == 2 else 3)
    b = 2 ** (n - 1)
    a = 1 if kind or n == 2 else 1 + b
    m = 2 ** (N - 1)
    d = pow(a, -1, m)
    x = a, b, 0, d
    assert b % (2**n) != 0 and a % 4 == d % 4 == 1 and a * d % m == 1
    assert all(
        stable(x, r, m, kind == 2 or kind == 1 and r == 0)
        for r in range(0, min(m, 512), 2)
    )
    if not kind and n > 2:
        assert (a - d - 2 * b) % (m // 2) == 0
    return [N, x]


def price(classes, needed, e):
    return e + 1 + (needed - 1) * ((e + classes - needed + 1) // (classes - needed + 1))


def price_table():
    keys = [(2, 2), (4, 3), (4, 2), (6, 3), (8, 3)]
    return {f"{c}/{r}": [price(c, r, e) for e in range(13)] for c, r in keys}


def run():
    return {
        "S3": finite_control(),
        "fixed": [verify(i) for i in range(2, 11)],
        "adversary": [[adversary(n, k) for k in range(3)] for n in range(2, 10)],
        "erased": price_table(),
    }

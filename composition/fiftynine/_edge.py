"""Integral loop elimination in site order and exact local arithmetic."""

from functools import reduce
from itertools import product
from math import gcd

I = (1, 0, 0, 1)
A = (1, 1, 0, 1)
B = (1, 0, -1, 1)
MARK = (2, 1, -1, 0)
PILOT = (1, 1, -1, 1, -1, -1)


def adj(L):
    a, b, c, d = L
    return d, -b, -c, a


def determinant(L):
    a, b, c, d = L
    return a * d - b * c


def tr(L):
    return L[0] + L[3]


def times(L, R):
    a, b, c, d = L
    u, v, w, t = R
    return a * u + b * w, a * v + b * t, c * u + d * w, c * v + d * t


def word(seq):
    return reduce(times, seq, I)


def scale(L, k):
    return tuple(k * v for v in L)


def inv(L):
    z = determinant(L)
    assert abs(z) == 1
    return scale(adj(L), z)


def smith(P):
    a, b, c, d = P
    C = (a - 1, b, c, d - 1)
    g = gcd(*C)
    assert g > 0
    return g, abs(determinant(C)) // g


def alphabet(L):
    return {s: times(inv(L), (1, s, -s, 1)) for s in (1, -1)}


def letters(n, oriented=False):
    for w in product((1, -1), repeat=n):
        if all(w >= w[i:] + w[:i] for i in range(1, n)) and (
            not oriented or all(w > w[::-1][i:] + w[::-1][:i] for i in range(n))
        ):
            yield w


def links(height, sign=1):
    for L in product(range(-height, height + 1), repeat=4):
        if determinant(L) == sign:
            yield L


def valuation(a, p):
    assert a
    z = 0
    while a % p == 0:
        a //= p
        z += 1
    return z


def defects(L):
    a, b, c, d = L
    g = gcd(a - d, b + c)
    r = 0 if g == 0 else ((a - d) // g) ** 2 + ((b + c) // g) ** 2
    p = 5
    while r and r % 2 == 0:
        r //= 2
    while p * p <= r:
        f = valuation(r, p)
        if f:
            yield p, valuation(g, p), f
            r //= p**f
        p += 4
    if r > 1:
        assert r % 4 == 1
        yield r, valuation(g, r), 1


def root(p, k):
    z = next(i for i in range(1, p) if (i * i + 1) % p == 0)
    m = p
    for _ in range(k - 1):
        z += m * (-((z * z + 1) // m) * pow(2 * z, -1, p) % p)
        m *= p
    assert (z * z + 1) % m == 0
    return z


def pos_witness(L, p, e, f):
    """Positive words at the sharp bound. Powers use Lagrange's theorem."""
    H = alphabet(L)
    if any(tr(a) == 0 for a in H.values()):
        return None
    h = max(valuation(tr(a), p) for a in H.values())
    r = next(s for s in H if tr(H[s]) % p)
    k = e + h + f
    q = p**k
    i = root(p, k)
    for z in [i, -i]:
        Q = (1, 1, -z, z)
        T = scale(times(times(adj(Q), H[r]), Q), pow(2 * z, -1, q))
        x, y, v, w = (u % q for u in T)
        if y % p ** (e + 1):
            break
    assert valuation(y, p) == e and v % p ** (e + f) == 0
    assert valuation(x - w, p) == h
    m = (x - w) * x * pow(determinant(H[r]), -1, q) % p ** (h + f)
    assert valuation(m, p) == h
    period = (p * p - 1) * (p * p - p) * p ** (4 * (k - 1))

    # Straight-line grammar. a=A, b=H[-r], K=a^-1 b, T=K a K^-1.
    def flip(seq):
        return [(s, -j) for s, j in seq[::-1]]

    def comm(C, D):
        return C + D + flip(C) + flip(D)

    a = [(r, 1)]
    K = [(r, -1), (-r, 1)]
    T = K + a + flip(K)
    V = comm(a, T)
    U = comm(a, K)

    def evaluate(seq1, seq2):
        def mul(left, right):
            return tuple(t % q for t in times(left, right))

        def power(X, b):
            R = I
            while b:
                if b % 2:
                    R = mul(R, X)
                X = mul(X, X)
                b //= 2
            return R

        def part(seq):
            return reduce(mul, (power(H[s], j % period) for s, j in seq), I)

        return mul(part(seq1), power(part(seq2), m))

    R = evaluate(V, U)
    Y = evaluate(V[::-1], U[::-1])  # cyclic rotation
    assert R == I
    assert valuation(gcd(q, smith(Y)[0]), p) == h + e
    assert tr(Y) % q == 2 and determinant(Y) % q == 1
    return {
        "link": L,
        "p": p,
        "e": e,
        "f": f,
        "h": h,
        "i": z,
        "r": r,
        "m": m,
        "period": period,
        "length": sum(j % period for s, j in V) + m * sum(j % period for s, j in U),
        "reverse": Y,
    }

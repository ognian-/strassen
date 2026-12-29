"""Divisibility-minimal reducible residue extensions of unramified Spin principal series."""

from collections import Counter
from itertools import combinations
from math import comb, factorial, gcd, isqrt, lcm


def extremum(m):
    assert m >= 3
    if m % 2:
        return comb(m, 2)
    a = m // 2
    cost = 2**a * factorial(a) + a * a
    blocks = 1
    while not a % 2:
        cost += factorial(a) ** blocks
        blocks *= 2
        a //= 2
        cost += a * a
    return cost + comb(a, 2)


def one_layer(m):
    r = m // 2
    return r * (m - r) + (0 if m % 2 else 2**r * factorial(r))


def phases(m, single=False):
    """Dyadic angles in [0,1/2], lifting the trivial angles through successive squares."""
    t = (0,) * m
    n = 1
    p = m
    balanced = True
    while p > 1:
        balanced = balanced and p % 2 == 0
        q = p // 2 if balanced or single else 1
        counts = Counter(t)
        assert counts[0] == p
        z = []
        for a, k in sorted(counts.items()):
            if not a:
                z.extend([0] * (p - q) + [n] * q)
            elif 2 * a == n or not balanced:
                z.extend([a] * k)
            else:
                assert not k % 2
                z.extend([a] * (k // 2) + [n - a] * (k // 2))
        t = tuple(z)
        n *= 2
        p -= q
        if single:
            break
    return t, n


def matches(v, n, sites):
    if not sites:
        yield ()
        return
    i = sites[0]
    for j in sites[1:]:
        for e in (-1, 1):
            if 2 * ((v[i] - e * v[j]) % n) == n:
                for rest in matches(v, n, tuple(a for a in sites[1:] if a != j)):
                    yield ((i, j, e), *rest)


def certificates(t, n):
    assert n > 0 and n & (n - 1) == 0
    for h in range(n.bit_length() - 1):
        v = tuple((a * 2**h) % n for a in t)
        for i, j in combinations(range(len(v)), 2):
            if {v[i], v[j]} == {0, n // 2}:
                yield h, (i, j), ()
        if len(t) % 2 == 0:
            for matching in matches(v, n, tuple(range(len(t)))):
                yield h, (), matching


def odd_primes(minimum):
    a = minimum + 1 + minimum % 2
    while True:
        if all(a % i for i in range(3, isqrt(a) + 1, 2)):
            yield a
        a += 2


def labels(m, certificate):
    _, real, edges = certificate
    if real:
        return tuple(0 if i in real else i + 1 for i in range(m))
    a = [0] * m
    for k, (i, j, e) in enumerate(edges, 1):
        a[i] = k
        a[j] = e * k
    return tuple(a)


def witness(m, single=False):
    t, n = phases(m, single)
    C = tuple(certificates(t, n))
    assert len(C) == (one_layer(m) if single else extremum(m))
    P = odd_primes(2 * m)
    prim = tuple(next(P) for _ in C)
    odd = lcm(*prim)
    angles = [a * odd for a in t]
    for c, q in zip(C, prim, strict=True):
        angles = [
            x + n * (odd // q) * b for x, b in zip(angles, labels(m, c), strict=True)
        ]
    return tuple(x % (n * odd) for x in angles), n * odd, prim


def reduction_index(t, n, d):
    v = [(a * d) % n for a in t]
    signs = 0 in v and any(2 * a == n for a in v)

    def apply(a):
        return min(a % n, (-a) % n)

    balanced = not n % 2 and Counter(map(apply, v)) == Counter(
        apply(x + n // 2) for x in v
    )
    neg = balanced and (signs or not len(t) % 2)
    return 2 ** (int(signs) + int(neg))


def panel(m, single=False):
    t, n = phases(m, single)
    C = list(certificates(t, n))
    x, N, P = witness(m, single)
    odd = N // n
    # Compute the required odd divisibilities directly on this one cyclic torus.
    cnt = Counter()
    for (h, A, B), q in zip(C, P, strict=True):
        terms = [x[i] for i in A] if A else [x[i] - e * x[j] for i, j, e in B]
        needed = lcm(*(odd // gcd(a, odd) for a in terms))
        assert needed == odd // q
        d = needed * 2**h
        assert reduction_index(x, N, d) == 2
        cnt[(h, "real" if A else "matching")] += 1
    # The odd supports are pairwise incomparable, so no smaller term divides one.
    assert len(set(P)) == len(C)
    return {
        "numerators": t,
        "dyadic_denominator": n,
        "slots": len(P),
        "layers": [[*k, v] for k, v in sorted(cnt.items())],
        "first_prime": P[0],
        "last_prime": P[-1],
        "denominator_bits": N.bit_length(),
    }


def run():
    T = {str(m): panel(m) for m in range(3, 9)}
    one = {str(m): panel(m, True) for m in range(3, 9)}
    x, n, P = witness(4)
    t, k = phases(4)
    rates = {str(m): [one_layer(m), extremum(m)] for m in range(3, 31)}
    return {
        "all": T,
        "single_layer": one,
        "bounds": rates,
        "D4": {
            "angles": x,
            "denominator": n,
            "prime_labels": P,
            "certificates": list(certificates(t, k)),
        },
    }

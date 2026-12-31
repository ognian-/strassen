"""Point counts for rational models with all of their disagreement at the nodes."""

from math import isqrt

from ..lvii_pilot.gln.density import chi, counts, fixed, gcd, mul, powers, rem


def coefficients(n, t):
    # a+b sqrt(2)=(n+sqrt(2))^3 (1+sqrt(2))^(2t).
    a, b = n**3 + 6 * n, 3 * n * n + 2
    if t:
        a, b = 3 * a + 4 * b, 2 * a + 3 * b
    assert a * a - 2 * b * b == (n * n - 2) ** 3
    return mul((-2, 0, 1), (4 * a, 16 * b, 12 * a, 8 * b, a))


def cycles(f, p):
    poly = list(f)
    infinity = int(poly[-1] % p == 0)
    if infinity:
        poly.pop()
    assert poly[-1] % p
    deriv = [i * poly[i] % p for i in range(1, len(poly))]
    while deriv and not deriv[-1]:
        deriv.pop()
    assert deriv and len(gcd(poly, deriv, p)) == 1
    # Degree of gcd(X^(p^i)-X,F), with zero and infinity counted once.
    sizes = []
    y = (0, 1)
    for i in range(1, 7):
        a, b = y, (1,)
        exponent = p
        while exponent:
            if exponent % 2:
                b = rem(mul(b, a), poly, p)
            exponent //= 2
            a = rem(mul(a, a), poly, p)
        y = b
        diff = list(b) + [0, 0]
        diff[1] -= 1
        n = len(gcd(poly, rem(diff, poly, p), p)) - 1 + infinity
        n -= sum(d for d in sizes if i % d == 0)
        assert n >= 0 and n % i == 0
        sizes.extend([i] * (n // i))
    assert sum(sizes) == 6
    return tuple(sizes)


def direct(f, p):
    """Count even at 3 and 5, allowing a zero of the binary form at infinity."""
    nonres = next(x for x in range(2, p) if chi(x, p) == -1)
    chars = [chi(x, p) for x in range(p)]
    one, two = int(chars[f[-1] % p]), int(f[-1] % p != 0)
    for v in range((p + 1) // 2):
        for u in range(p):
            x, y = 0, 0
            for z in f[::-1]:
                x, y = (x * u + y * v * nonres + z) % p, (x * v + y * u) % p
            if v == 0:
                one += chars[x]
            two += (1 if v == 0 else 2) * chars[(x * x - nonres * y * y) % p]
    assert (one * one + two) % 2 == 0
    return -one, (one * one + two) // 2, cycles(f, p)


def pair(n):
    q = n * n - 2
    forms = [coefficients(n, t) for t in (0, 1)]
    records = []
    marked = []
    for p in range(3, 128, 2):
        if p == q or any(p % i == 0 for i in range(2, isqrt(p) + 1)):
            continue
        data = [counts(f, p) if p > 5 else direct(f, p) for f in forms]
        signals = [list(powers(d, p, 12)) for d in data]
        assert signals[0] == signals[1], (n, p, data)
        active = p % 8 == 3 and chi(q, p) == 1
        for k in range(1, 13):
            nodes = [fixed(cyc, k) for _, _, cyc in data]
            assert (nodes[0] != nodes[1]) == (k % 2 == 1 and active)
            if nodes[0] != nodes[1]:
                assert set(nodes) == {4, 8}
                assert (
                    signals[0][k - 1] - 2 * p**k * nodes[0]
                    != signals[1][k - 1] - 2 * p**k * nodes[1]
                )
        if active:
            marked.append(p)
        records.append([p, *data])
    return {"forms": forms, "marked": marked, "local": records}


def run(times, inputs):
    return {str(n): pair(n) for n in [3, 5]}

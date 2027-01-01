"""Two exact checks supplementing the Campaign LX discussion. Python 3.10+.

Use the same N odd heights twice. The sign of the original tail alternates,
and its magnitude is twice the integral of x^(2N+1)(1-x)^2/(1+x^2).
For the Euler transform take T_r = integral x(1-x)^2(1-x^2)^r dx.
Summing T_r/2^r from r=0 gives pi-3 by the geometric series. The remainder
after N terms lies between T_N/2^N and 2*T_N/2^N. Only the error certificate
needs an additional height.

For Gaussian directions use one u>v>0 per odd split rational prime p=u²+v².
The real parts of the truncations of F_3(T), with T=(u+iv)^8/p^4, are
rational. Sort exactly before comparing absolute errors of at most 2^-B.
"""

from fractions import Fraction as Q
from itertools import pairwise
from math import comb, isqrt


def pi_test(n):
    masses = [Q(1, 3 * comb(2 * j + 4, 3)) for j in range(n + 1)]
    direct = 3 + 2 * sum((-1) ** j * t for j, t in enumerate(masses[:n]))
    euler = Q(3)
    for r in range(n):
        euler += masses[0] / 2**r
        masses = [a - b for a, b in pairwise(masses)]
    tail = masses[0] / 2**n
    lo, hi = euler + tail, euler + 2 * tail
    m = 2 * n + 1
    lower, upper = Q(2, (m + 1) * (m + 2) * (m + 3)), Q(2, m * (m + 1) * (m + 2))
    bounds = sorted([direct + (-1) ** n * t for t in (lower, upper)])
    assert bounds[0] < lo < hi < bounds[1]
    print(
        n,
        "odd heights, direct absolute error in",
        float(lower),
        float(upper),
        "Euler absolute error in",
        float(tail),
        float(2 * tail),
    )


def gaussian_test(n=10**6):
    prime = bytearray([1]) * (n + 1)
    prime[0:2] = bytes(2)
    for i in range(2, isqrt(n) + 1):
        if prime[i]:
            prime[i * i :: i] = bytes((n - i * i) // i + 1)
    panels = [[] for _ in range(3)]
    for u in range(2, isqrt(n) + 1):
        for v in range(1, min(u - 1, isqrt(n - u * u)) + 1):
            p = u * u + v * v
            if not prime[p]:
                continue
            x, y = u, v
            for _ in range(3):
                x, y = x * x - y * y, 2 * x * y
            c = Q(x, p**4)
            assert c.denominator == p**4
            a = Q(1, 3) + c / 12
            b = a + (2 * c * c - 1) / 30
            d = b + (4 * c * c * c - 3 * c) / 60
            for items, value in zip(panels, (a, b, d)):
                items.append((value, p))
    assert {p for _, p in panels[0]} == {p for p in range(5, n + 1, 4) if prime[p]}
    for h, items in enumerate(panels, 1):
        items.sort()
        gap, p, q = min((b - a, p, q) for (a, p), (b, q) in pairwise(items))
        assert gap > 0
        bits = 1
        while gap * 2 ** (bits - 1) <= 1:
            bits += 1
        print(
            "H",
            h,
            "count",
            len(items),
            "min gap",
            float(gap),
            "B",
            bits,
            "closest norms",
            p,
            q,
        )


if __name__ == "__main__":
    for n in (32, 64, 128):
        pi_test(n)
    gaussian_test()

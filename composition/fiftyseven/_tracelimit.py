"""Positive-root bounds on reciprocal differences by two Descartes tests."""

from itertools import accumulate, pairwise

from gmpy2 import mpz

from .raykeys import r


def changes(W):
    return sum(a * b < 0 for a, b in pairwise(x for x in W if x))


def upper(D, goal=0, passes=6):
    k = D[-1][0]
    f = [0] * (2 * k + 1)
    for i, c in D:
        f[k - i] = c
        f[k + i] = -c
    d = 0
    while sum(f) == 0:
        f = list(accumulate(f))[:-1]
        d += 1
    sign = r.sign(sum(f))
    best = changes(f)
    h = 0
    for j in range(passes):
        if best <= goal:
            break
        f = list(accumulate(f))
        if sign * f[-1] < 0:
            break
        z = changes([*f, sign])
        if z < best:
            h = j + 1
            best = z
    return [best, d, h]


def transformed(D):
    # F= sum(d_k (x^k-x^-k))/(x-x^-1), in the variable x+x^-1-2
    k = D[-1][0]
    out = [0] * k
    for i, c in D:
        b = mpz(i)
        for j in range(i):
            out[j] += b * c
            b = b * (i * i - (j + 1) ** 2) // ((2 * j + 2) * (2 * j + 3))
    return out


def evaluate(D, p, q=1):
    # Sign at a rational point. Use sparse evaluation from both ends.
    def horner(S):
        k, v = S[0]
        u = 1
        for i, c in S[1:]:
            m = abs(i - k)
            u *= q**m
            v = v * p**m + u * c
            k = i
        return v

    a = D[-1][0] + D[0][0]
    return r.sign(p**a * horner(D[::-1]) - q**a * horner(D))

"""When thickness or its successor is divisible by the odd residue characteristic."""

from collections import Counter
from functools import cache
from itertools import product
from time import perf_counter


def remove(p, j):
    a = 0
    while j % p == 0:
        j //= p
        a += 1
    return a, j


def first(p, n, r):
    assert p >= 3 and n % 2 == 1 and n >= 3
    if n % p == 0:
        a, m = remove(p, n)
        if r is not None and 2 * r - 2 <= a:
            if 2 * r - 2 == a and pow(m, (p - 1) // 2, p) == 1:
                return [2, 2 * n, a, "low tie"]
            return None
        return [2, 2 * n, a, "low"]
    if (n - 1) % p == 0 and r is not None:
        a, m = remove(p, n - 1)
        k = 2 * r + a
        return [k, (n - 1) * k + 2 * r, a, "high tie"]
    return None


def exponent(p, n, r, M):
    event = first(p, n, r)
    if event is None:
        return 0
    _, b, a, _ = event
    return max(0, M - b - a - 1)


def multiply(p, x, y):
    return tuple(sum(x[j] * y[i - j] for j in range(i + 1)) % p for i in range(len(x)))


def series(p, u, q, L, eps):
    power = u
    x = (1,) + (0,) * (len(u) - 1)
    j = q - int(eps < 0)
    while j:
        if j & 1:
            x = multiply(p, x, power)
        power = multiply(p, power, power)
        j //= 2
    xp = multiply(p, x, u)
    if eps < 0:
        x, xp = xp, x
    return tuple((v + (xp[i - L] if i >= L else 0)) % p for i, v in enumerate(x))


@cache
def teich(p, h):
    return tuple(pow(i, p**h, p**h) for i in range(p))


def read(p, x):
    v = teich(p, len(x))
    return sum(v[i] * p**j for j, i in enumerate(x)) % p ** len(x)


def values(p, q, L, eps, h, tail):
    u = tuple(tail) + (0,) * (h - len(tail))
    x = read(p, u)
    y = read(p, series(p, u, q, L, eps))
    z = (pow(x, q, p**h) + p**L * pow(x, q + eps, p**h)) % p**h
    return y, z


def probe(p, q, L, eps, price):
    a, m = remove(p, q)
    alpha = pow(m, -1, p) if eps < 0 else -m % p
    h = a + 1 + price
    digits = p ** (a + 1)
    corrections = set()
    counts = [Counter(), Counter()]
    stable = {}
    for i in range(1, p):
        if pow(pow(i, q, p), (p - 1) // 2, p) != 1:
            continue
        for tail in product(range(p), repeat=price):
            y, z = values(p, q, L, eps, h, (i, *tail))
            assert (z - y) % digits == 0
            c = ((z - y) % p**h) // digits
            if (eps < 0 and L > a and i == 1) or (L == a and i == alpha):
                corrections.add(c)
            for k in range(1, price + 1):
                prefix = (i, *tail[:k])
                assert stable.setdefault(prefix, c % p**k) == c % p**k
            counts[0][y] += 1
            counts[1][z] += 1
    return [len(corrections), *(sum(v * v for v in group.values()) for group in counts)]


def run(times, inputs):
    t = perf_counter()
    rows = []
    for p, n, r in [
        (3, 3, 2),
        (5, 5, 2),
        (7, 7, 2),
        (3, 9, None),
        (3, 9, 2),
        (3, 9, 1),
        (3, 45, 2),
        (3, 45, 3),
        (3, 27, 2),
        (3, 27, 3),
        (7, 21, 2),
        (3, 7, 0),
        (3, 19, 3),
        (5, 11, 2),
        (7, 15, 2),
        (5, 51, None),
        (5, 7, 2),
    ]:
        event = first(p, n, r)
        obs = []
        if event or (p, n, r) == (3, 45, 2):
            eps = -1 if n % p == 0 else 1
            q = n if eps < 0 else n - 1
            a, _ = remove(p, q)
            for price in (1, 2, 3):
                L = (a + 5 if r is None else 2 * r - 2) if eps < 0 else a
                test = probe(p, q, L, eps, price)
                assert test[0] == (p**price if event else 0)
                if price == 1:
                    assert (test[1] != test[2]) == bool(event)
                obs.append(test)
        rows.append([p, n, r, event, obs])
    times["normalized"] = perf_counter() - t
    return {"series_and_integer": rows}

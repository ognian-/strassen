"""Small independent point counts for density.md and nodes.md."""

from functools import lru_cache
from itertools import permutations
from math import comb, lcm


def chi(x, p):
    z = pow(x % p, (p - 1) // 2, p)
    return z if z < 2 else -1


def evaluate(f, x, p):
    a = 0
    for c in f[::-1]:
        a = (x * a + c) % p
    return a


def mul(f, g):
    out = [0] * (len(f) + len(g) - 1)
    for i, a in enumerate(f):
        for j, b in enumerate(g):
            out[i + j] += a * b
    return tuple(out)


def power(f, k):
    out = (1,)
    for _ in range(k):
        out = mul(f, out)
    return out


def rem(f, g, p):
    f = list(f)
    u = pow(g[-1], -1, p)
    while len(f) >= len(g):
        c = f[-1] * u
        i = len(f) - len(g)
        for j, b in enumerate(g):
            f[i + j] = (f[i + j] - c * b) % p
        f.pop()
    while f and not f[-1] % p:
        f.pop()
    return tuple(i % p for i in f)


def gcd(f, g, p):
    while g:
        f, g = g, rem(f, g, p)
    return f


def orbits(f, p):
    """Frobenius cycles via the fixed points of the first six powers."""
    a = list(f)
    if not a[-1] % p:
        a.pop()
    assert len(a) >= 6 and a[-1] % p
    derivative = tuple(i * a[i] for i in range(1, len(a)))
    if len(gcd(a, derivative, p)) > 1:
        raise ValueError("singular sextic")
    x = (0, 1)
    cycles = []
    for i in range(1, 7):
        y = (1,)
        for b in bin(p)[2:]:
            y = rem(mul(y, y), a, p)
            if b == "1":
                y = rem(mul(y, x), a, p)
        x = y
        u = list(x) + [0, 0]
        u[1] -= 1
        g = gcd(a, rem(u, a, p), p)
        n = len(g) - 1 + int(len(a) == 6) - sum(d for d in cycles if i % d == 0)
        assert n >= 0 and n % i == 0
        cycles.extend([i] * (n // i))
    assert sum(cycles) == 6
    return tuple(cycles)


def fixed(cycles, k):
    r = sum(d for d in cycles if k % d == 0)
    s = sum(d for d in cycles if 2 * k % d == 0)
    return 1 + comb(r, 2) + (s - r) // 2


@lru_cache(None)
def counts(f, p):
    """Trace, second coefficient, cycle lengths, including the point at infinity."""
    assert len(f) == 7 and p > 5
    cyc = orbits(f, p)
    # Over F_(p²) write x=u+v sqrt(d). The quadratic character is
    # the prime-field character of the norm, including at a zero.
    d = next(i for i in range(2, p) if chi(i, p) == -1)
    chars = [chi(i, p) for i in range(p)]
    values = [evaluate(f, u, p) for u in range(p)] + [f[6] % p]
    assert values.count(0) == cyc.count(1)
    a = -sum(chars[x] for x in values)
    s = nonzero = sum(x != 0 for x in values)
    for v in range(1, (p + 1) // 2):
        vd = v * d
        for u in range(p):
            x, y = 0, 0
            for z in f[::-1]:
                x, y = (x * u + y * vd + z) % p, (x * v + y * u) % p
            t = (x * x - d * y * y) % p
            s += 2 * chars[t]
            nonzero += 2 * (t != 0)
    assert p * p + 1 - nonzero == cyc.count(1) + 2 * cyc.count(2)
    assert (a * a + s) % 2 == 0
    return a, (a * a + s) // 2, cyc


def powers(data, p, n=6):
    """Newton identities give all smooth correction terms through degree n."""
    a, b, cycles = data
    coeff = [1, -a, b, -p * a, p * p]
    traces = [0]
    for i in range(1, 2 * n + 1):
        traces.append(
            -sum(coeff[j] * traces[i - j] for j in range(1, min(4, i - 1) + 1))
            - (i * coeff[i] if i <= 4 else 0)
        )
    for k in range(1, n + 1):
        x = traces[k] ** 2 - traces[2 * k]
        assert x % 2 == 0
        yield x // 2 + p**k * fixed(cycles, k)


def cubic(d):
    return mul((-2, 0, 0, d), (-1, 0, 0, 2 * d))


def quartic():
    # In Z[s]/(s²-5) take the constant parts of
    # 2*((s-2)^3*(x+s)^6 + 2*(s-2)*(x+s)^4*(x-s)^2).
    def term(a, b, c):
        f = ((1, 0),)
        for u, v in [(0, 1)] * a + [(0, -1)] * b + [(-2, 1)] * c:
            z = [[0, 0] for _ in range(len(f) + int(u == 0))]
            for i, (r, t) in enumerate(f):
                z[i][0] += u * r + 5 * v * t
                z[i][1] += u * t + v * r
                if u == 0:
                    z[i + 1][0] += r
                    z[i + 1][1] += t
            f = z
        return [r for r, _ in f]

    return tuple(
        2 * u + 4 * v for u, v in zip(term(6, 0, 3), term(4, 2, 1), strict=True)
    )


def curves(d):
    g = (-1, 0, d)
    return tuple(x + 3 * y for x, y in zip(power(g, 3), (*g, 0, 0, 0, 0), strict=True))


def permutations_check():
    table = {}
    for v in permutations(range(6)):
        seen = set()
        c = []
        for i in range(6):
            if i in seen:
                continue
            k = 0
            while i not in seen:
                k += 1
                seen.add(i)
                i = v[i]
            c.append(k)
        cyc = tuple(sorted(c))
        sign = sum({v[i], v[j]} == {i, j} for i in range(6) for j in range(i))
        f = fixed(cyc, 1)
        assert f == 1 + sign
        table[cyc] = (lcm(*cyc), f)
    assert len(table) == 11
    for order, f in table.values():
        for other, g in table.values():
            if order == other and f != g and abs(f - g) <= 4:
                assert (f in (1, 8)) != (g in (1, 8))
    return [
        {"cycles": c, "order": v[0], "fixed": v[1]} for c, v in sorted(table.items())
    ]


def run():
    report = []
    for p in range(7, 128, 2):
        if any(p % d == 0 for d in range(3, p, 2)):
            continue

        def split(d, p=p):
            return chi(d, p) == 1

        def trace(f, p=p):
            return -sum(chi(evaluate(f, x, p), p) for x in range(p))

        row = {"p": p}
        if split(2):
            u, v, w = map(trace, [(0, -1, 0, 1), (0, 2, 4, 1), (1, 0, 0, 1)])
            assert not (split(-1) and split(-3)) or w != 0
            if not (split(-1) and split(-3)):
                assert u * w == v * w
            row["products"] = [2 * p + u * w, 2 * p + v * w]
        a, b = [counts(curves(d), p) for d in (1, 5)]
        assert (a[1] != b[1]) == (split(-1) and split(-3) and not split(5))
        if a[1] == b[1]:
            assert abs(a[0]) == abs(b[0])
        row["seven_eighths"] = [a, b]
        t = (0, -12, 0, -20, 0, -3, 0)
        a, b = [counts(tuple(x * d for x in t), p) for d in (1, 5)]
        assert a[1] == b[1] and a[0] == chi(5, p) * b[0]
        assert (a[0] != b[0]) == (split(-1) and split(2) and split(-3) and not split(5))
        row["fifteen_sixteenths"] = [a, b]
        a, b = [counts(cubic(d), p) for d in (1, 2)]
        diff = split(-3) and pow(2, (p - 1) // 3, p) != 1
        assert a[1] - b[1] == 3 * p * diff
        assert list(powers(a, p)) == list(powers(b, p))
        row["cubic"] = [a, b]
        if split(-5):
            a, b = [counts(f, p) for f in [(1, 0, -2, 0, -2, 0, 1), quartic()]]
            assert a[1] - b[1] == 4 * p * (not split(5))
            assert list(powers(a, p)) == list(powers(b, p))
            row["quartic"] = [a, b]
        report.append(row)
    return {"places": report, "permutations": permutations_check()}

"""Independent arithmetic controls for the mid-LIV descent assessment."""

import json
from collections import Counter
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product
from math import comb, factorial, gcd, prod

from . import branches, forestprobe


def formal(maximum=11):
    # Polynomial identities in c,x,y, evaluated before reduction mod p.
    # A c^j term of the logarithm involves a denominator j+1.
    def add(a, b):
        d = a.copy()
        for k, r in b.items():
            d[k] = d.get(k, 0) + r
        return {k: r for k, r in d.items() if r}

    def mul(a, b):
        d = {}
        for (u, i, j), r in a.items():
            for (v, k, m), t in b.items():
                if u + v >= maximum:
                    continue
                z = (u + v, i + k, j + m)
                d[z] = d.get(z, 0) + r * t
        return {k: r for k, r in d.items() if r}

    def series(v, coef):
        g = {}
        power = {(0, 0, 0): 1}
        for k in range(1, maximum + 1):
            power = mul(power, v)
            g = add(g, mul(power, {(k - 1, 0, 0): coef(k)}))
        return g

    def log(k):
        return Fraction((-1) ** (k - 1), k)

    def exp(k):
        return Fraction(1, factorial(k))

    x = {(0, 1, 0): 1}
    y = {(0, 0, 1): 1}
    xy = {(1, 1, 1): 1}
    assert series(add(add(x, y), xy), log) == add(series(x, log), series(y, log))
    assert series(series(x, exp), log) == series(series(x, log), exp) == x
    for p in (2, 3, 5, 7, 11):
        u = {}
        for _ in range(p):
            u = add(add(u, x), mul(u, {(1, 1, 0): 1}))
        assert u == {(i - 1, i, 0): comb(p, i) for i in range(1, p + 1)}
        assert [k for k, v in u.items() if v % p] == [(p - 1, p, 0)]
    return maximum


def finite(p, n, r):
    # A=F_p[s]/s^n, c=s^r. Compute the multiplication table in A directly.
    values = list(product(range(p), repeat=n))
    zero = values[0]
    unit = (1,) + zero[1:]

    def add(x, y):
        return tuple((a + b) % p for a, b in zip(x, y))

    def mul(x, y):
        return tuple(sum(x[j] * y[i - j] for j in range(i + 1)) % p for i in range(n))

    def c(x):
        return zero[:r] + x[: n - r]

    def u(x):
        return add(unit, c(x))

    def star(x, y):
        return add(add(x, y), c(mul(x, y)))

    def repeat(x):
        z = zero
        for _ in range(p):
            z = star(z, x)
        return z

    sizes = Counter(u(x) for x in values)
    assert len(sizes) == p ** (n - r) and set(sizes.values()) == {p**r}
    assert all((u(x) == unit) == (not any(x[: n - r])) for x in values)
    power = [repeat(x) for x in values]
    first = min([j for z in power for j, v in enumerate(z) if v] + [n])
    assert first == min(n, r * (p - 1))
    # Compare traces and discriminants of the basis 1,t.
    trace = (2 % p, c(unit))
    assert (trace == (0, zero)) == (p == 2 and r == n)
    assert (mul(c(unit), c(unit)) == zero) == (n <= 2 * r)

    def logarithm(x):
        term = x
        z = x
        for j in range(2, (n - 1) // r + 2):
            term = c(mul(term, x))
            z = add(z, tuple(v * (-1) ** (j - 1) * pow(j, -1, p) % p for v in term))
        return z

    flat = first == n
    logs = {x: logarithm(x) for x in values} if flat else {}
    if flat:
        assert len(set(logs.values())) == len(values)
    for x, y in product(values, repeat=2):
        z = star(x, y)
        assert u(z) == mul(u(x), u(y))
        if flat:
            assert logs[z] == add(logs[x], logs[y])
    return [p, n, r, len(sizes), p**r, first, len(values) ** 2]


def jets():
    groups = [
        finite(p, n, r)
        for p, b in [(2, 5), (3, 4), (5, 3), (7, 2)]
        for n in range(1, b + 1)
        for r in range(1, n + 1)
    ]
    # Reduce the two functions of x=z(z-s), y=zx and a separate test polynomial
    # without dividing by the separation.
    rings = 0
    for s in range(-5, 6):
        for z in range(-6, 7):
            x = z * (z - s)
            y = z * x
            assert y * y == s * x * y + x**3

            def f(t):
                return sum((i + 1) * t**i for i in range(9))

            d = sum((i + 1) * s ** (i - 1) for i in range(1, 9))
            assert f(s) - f(0) == s * d
            if s == 0:
                assert d == 2
            rings += 1
    # The conductor of the two historical nodes on the rational normalization.
    points = [(0, 2), (0, -2), (1, 5), (1, -5)]
    assert all(z * z == (4 * x + 1) * (x + 4) for x, z in points)
    signs = [[1, -1, 0, 0], [0, 0, 1, -1]]
    assert all(sum(a) == 0 for a in signs)
    # The two signed jumps have a common integral right inverse.
    assert [[v[0], v[2]] for v in signs] == [[1, 0], [0, 1]]
    return {
        "series_modulus": formal(),
        "affine_charts": rings,
        "groups": groups,
        "multiplications": sum(q[-1] for q in groups),
        "two_nodes": signs,
    }


def characters():
    # A polynomial of degree at most four vanishing at five distinct
    # rational x is zero. Translation denominators are cleared first.
    roots = [0, 1, -1]

    def H(x, b):
        return x * x - 2 * b * x + 1 - 2 * b * b

    signs = [[1] * 4]
    for b in roots:
        for x in range(2, 7):
            y2 = x**3 - x
            assert (3 * x * x - 1) ** 2 - 4 * y2 * (2 * x + b) == H(x, b) ** 2
        sig = [1]
        for a in roots:
            k = 3 * a * a - 1
            r = 1 if a == b else -1
            for x in range(2, 7):
                d = x - a
                xnum = a * d + k
                top = xnum * xnum - 2 * b * xnum * d + (1 - 2 * b * b) * d * d
                assert top == -k * r * H(x, b)
            sig.append(r)
        signs.append(sig)
    assert all(sum(x * y for x, y in zip(a, b)) == 0 for a, b in combinations(signs, 2))

    def panel(n):
        for P in combinations_with_replacement([1, 2, 3], n):
            yield (
                min(sum(a[i] != b[i] for i in P) for a, b in combinations(signs, 2)),
                P,
            )

    best = [max(panel(i)) for i in range(1, 6)]
    assert [q for q, w in best] == [0, 1, 2, 2, 3]
    return {"O_P_R_S": signs, "best": best}


def trace_lattice(tau):
    # omega^2=tau omega-1. Compare determinant and trace descriptions
    # of multiplication, and test the agreement on all n-division points.
    def norm(a, b):
        return a * a + tau * a * b + b * b

    def tr(a, b):
        return 2 * a + tau * b

    for a, b in product(range(-7, 8), repeat=2):
        assert a * (a + tau * b) + b * b == norm(a, b)
        assert norm(1 - a, -b) - 1 - norm(a, b) == -tr(a, b)
    c = [[1, 0, 0], [-1, 2, tau]]
    minors = [
        c[0][i] * c[1][j] - c[1][i] * c[0][j] for i, j in combinations(range(3), 2)
    ]
    index = gcd(*minors)
    # For q=1 we need tr(h)=-n. Count the reductions liftable to this trace,
    # then test whether the two generators of E[n] are killed by h modulo n.
    samples = []
    for n in range(1, 17):
        degree = agreed = 0
        for a, b in product(range(n), repeat=2):
            if (n + tr(a, b)) % (index * n):
                continue
            degree += 1
            image = tuple(x % n for x in (a, b, -b, a + tau * b))
            agreed += int(not any(image))
        assert bool(agreed) == (index == 1)
        samples.append([n, degree, agreed])
    return {"matrix": c, "smith": [1, index], "covers": samples}


def signature(v):
    return sum(v), prod(x**x for x in v)


def pair_jets():
    # Integer exponents. A common analytic clock multiplies the same
    # two scalar terms in the principal part of the pole at -1.
    seen = {}
    same = []
    for e in combinations_with_replacement(range(1, 13), 3):
        q = signature(e)
        if q in seen:
            same.append([seen[q], e])
        seen[q] = e
    assert same == [[(1, 8, 9), (3, 3, 12)]]
    x, y = same[0]
    assert signature(x) == signature(y) == (18, 2**24 * 3**18)
    vals = [[sum(min(m, i) for i in v) for m in range(14)] for v in (x, y)]
    for v, row in zip((x, y), vals):
        assert [2 * row[i] - row[i - 1] - row[i + 1] for i in range(1, 13)] == [
            v.count(i) for i in range(1, 13)
        ]
    return {
        "triples": comb(14, 3),
        "matched": same,
        "precision": vals,
        "squares": [sum(z * z for z in v) for v in (x, y)],
    }


def diagrams():
    # Keep four named arrows. Count kernels of every substack by enumerating
    # the domain, then precompose the fourth arrow with a marked vector.
    out = []
    for n in range(1, 5):
        tot = 3**n
        zeros = (0,) * n
        one = (1,) + zeros[1:]
        values = list(product(range(3), repeat=n))

        def add(a, b):
            return tuple((x + y) % 3 for x, y in zip(a, b))

        def shift(a):
            return (0,) + a[:-1]

        def neg(a):
            return tuple((-x) % 3 for x in a)

        def read(a, b, flag):
            z = add(add(a, b), shift(b))
            if flag:
                z = add(z, shift(shift(b)))
            return z

        visible = []
        tests = []
        u0 = read(zeros, one, False)
        for flag in (False, True):
            sig = Counter()
            for a, b in product(values, repeat=2):
                images = [a, b, add(a, b), read(a, b, flag)]
                sig[sum(1 << j for j, y in enumerate(images) if y == zeros)] += 1
            v = [sum(d for m, d in sig.items() if m & q == q) for q in range(16)]
            assert v[12] == 3 and v[0] == tot * tot
            visible.append(v)
            tests.append(list(read(neg(u0), one, flag)))
        assert visible[0] == visible[1] and (tests[0] == tests[1]) == (n < 3)
        out.append({"precision": n, "kernels": visible[0], "marked": tests})
    return out


def balances():
    # Check log-place cancellation multiplicatively on the signed sixth row.
    table = []
    for j in range(7):
        a = (-1) ** j * comb(6, j)
        orders = []
        for p in (2, 3, 5):
            orders.append(sum(int(a % (p**t) == 0) for t in range(1, 6)))
        balance = abs(a) * prod(Fraction(1, p) ** v for p, v in zip((2, 3, 5), orders))
        assert balance == 1
        table.append([a, *orders])
    # The images for graph-norm limits are controlled by normalized interval
    # indicators in L² and means on the stronger H¹ target, respectively.
    intervals = []
    for i in range(1, 8):
        s = Fraction(1, 2**i)
        small = s / 2
        # The squared gap of two rank-one orthogonal projections.
        gap2 = 1 - min(s, small) ** 2 / (s * small)
        # Exact square integral of the normalized triangular kernel.
        weights = (1, -1 / s)
        tri = sum(
            u * v * s ** (i + j + 1) / (i + j + 1)
            for i, u in enumerate(weights)
            for j, v in enumerate(weights)
        )
        assert tri == s / 3
        assert gap2 == Fraction(1, 2)
        intervals.append([str(s), str(gap2), str(tri)])
    return {"pascal": table, "intervals": intervals}


def run():
    return {
        "diagrams": diagrams(),
        "balances": balances(),
        "conductor": jets(),
        "translations": characters(),
        "square": trace_lattice(0),
        "hexagonal": trace_lattice(-1),
        "pole": pair_jets(),
        "forest": forestprobe.run(),
        "branches": branches.run(),
    }


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("use assertions")
    print(json.dumps(run(), sort_keys=True, indent=2))

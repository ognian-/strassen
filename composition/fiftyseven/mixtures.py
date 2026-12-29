"""Averages of complete returns that hide changes visible on every member."""

from fractions import Fraction as Q
from functools import reduce
from math import comb, gcd, lcm

from sympy import Matrix

from ..fiftysix import compasspairs as c
from ..fiftysix import slotguard as guard
from ..fortyseven.common import get
from .doublepower import delta, extend, text
from .tenth import compute, triple

REQUIRES = ("doublepower",)


def scaled(D, s):
    a = Q(s, 2)
    b = a * (a + 1) / 2
    P = b * (a + 1) * a
    j = 2 * (
        b * (a + 1) * a * (a + 1) * (a + 2) / 6 * (a + Q(3, 2)) * (a + Q(1, 4)) - P * P
    )
    product = reduce(c.mul, ([a, 4], [a + 1, 4], [a + 1, 2], [a, 1]))
    assert product[0] == 2 * P
    n = len(D)
    t = j * D[2]
    for i, b in enumerate(product[1:], 1):
        m = sum(x * 2 ** (h * i) for h, x in enumerate(D))
        t += P * b * (Q(m, 2 ** (n * i) - 1) - Q(D[2], 4**i))
    return t


def derivative(D):
    # Derivative at one by interpolation of a polynomial of degree at most eight.
    F = [scaled(D, s) for s in range(10)]
    assert F[1] == c.formula(D)
    assert sum((-1) ** s * comb(9, s) * v for s, v in enumerate(F)) == 0
    return sum(
        (F[s] - F[1]) * Q((-1) ** (s + 1) * comb(8, s), 8 * (1 - s))
        for s in range(9)
        if s != 1
    )


def integers(w):
    k = lcm(*(x.denominator for x in w))
    A = [int(x * k) for x in w]
    g = gcd(*A)
    return [v // g for v in A]


def combine(terms, weights, n):
    assert len(terms) == len(weights)
    D = [
        sum(z * v[-1][i] for v, z in zip(terms, weights, strict=True))
        for i in range(n // 2)
    ]
    bills = {}
    g = 0
    for (x, y, V), b in zip(terms, weights, strict=True):
        u, v = text(x, n), text(y, n)
        assert c.power(u) == c.power(v)
        assert extend(V) == delta(c.power(c.alt(u)), c.power(c.alt(v)))
        g += b * guard.compare(u, v)["difference"]
        bills[x] = bills.get(x, 0) + b
        bills[y] = bills.get(y, 0) - b
    assert sum(bills.values()) == 0 and any(D)
    D = extend(D)
    assert not c.formula(D)
    return {
        "period": n,
        "bills": [[k, v] for k, v in sorted(bills.items()) if v],
        "counts": weights,
        "total": sum(z for z in bills.values() if z > 0),
        "D": D,
        "derivative": str(derivative(D)),
        "guard": g,
    }


def common(data):
    n = data["size"]
    A = data["common"]
    assert n == 20 and len(A) == 2
    x, y = [c.formula(extend(v)) for _, _, v in A]
    out = combine(A, integers([y, -x]), n)
    assert len(out["bills"]) == 3
    F = Q(0)
    H = Q(n, 4) * Q(out["derivative"])
    for a, z in out["bills"]:
        F += z * compute(n, a)[10].get(0, Q(0))
        H += Q(2187, 2048) * z * triple(text(a, n)) ** 2
    assert F or H
    t = 2 * sum(Q(1, (2 * k + 1) * 3 ** (2 * k + 1)) for k in range(32))
    y = sorted(n * v * F + H for v in (t, t + Q(1, 3**64)))
    assert y[0] * y[1] > 0
    out.update(
        {"tenth": str(F), "tenth_price": str(H), "tenth_sign": 1 if y[0] > 0 else -1}
    )
    return out


def allscales(data):
    n = data["size"]
    basis = data["basis"]
    assert n == 18 and len(basis) == 7
    P = [-1, 2, -1]
    for x in (2, 4, 8, 16):
        P = c.mul(P, [-x, 1 + x * x, -x])
    v = [0] * 4 + list(map(int, P)) + [0] * 3
    assert v == extend(v[1 : n // 2 + 1])
    A = Matrix([extend(x[-1]) for x in basis])
    z = integers([Q(str(q)) for q in A.T.gauss_jordan_solve(Matrix(v))[0]])
    out = combine(basis, z, n)
    for t in (2, 4, 8, 16):
        assert not sum(x * t**h for h, x in enumerate(out["D"]))
    assert all(not scaled(out["D"], s) for s in range(10))
    return out


def run(times, inputs):
    panel = {v["size"]: v for v in get("doublepower", inputs)}
    return {"all": allscales(panel[18]), "one": common(panel[20])}

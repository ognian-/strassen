"""Fibrewise separation, Whittaker moments and an integral observation ring."""

from itertools import product
from math import lcm

from sympy import ZZ, Matrix
from sympy.matrices.normalforms import smith_normal_form

from . import descent as d
from . import parity as p
from . import triality as t


def cmul(u, v):
    # z^3=z+2.
    a, b, h = u
    x, y, r = v
    w = b * r + y * h
    return (
        (a * x + 2 * w) % 17,
        (a * y + b * x + w + 2 * h * r) % 17,
        (a * r + b * y + h * x + h * r) % 17,
    )


def cpow(u, n):
    t = (1, 0, 0)
    while n:
        if n & 1:
            t = cmul(t, u)
        u = cmul(u, u)
        n >>= 1
    return t


def coordinates():
    assert not any((t**3 - t - 2) % 17 == 0 for t in range(17))
    T, Y = (0, 0, 6), (0, 3, 10)
    q = cmul(T, T)
    h = (q[0] - 3, q[1], q[2])
    f = cmul(cmul((3, 0, 0), q), cmul(h, (q[0] + 3, q[1], q[2] - 42)))
    assert cpow(Y, 4) == f and cpow(T, 17) != T
    assert cpow(T, 2456) == cpow(h, 2456) == (16, 0, 0)
    return {"T": T, "y": Y, "rhs": f}


def raw(x, y):
    z = p.total(x, y)
    a = t.integral(t.mul(t.mul(p.tr(x), p.tr(y)), p.tr(z)))
    b = t.mixed(y, z)
    return a + 2 * b


def scalar(k, e, i):
    x = p.rep(k, e, p.V)
    y = p.rep(k, e, p.total(p.W, p.B[i]))
    vals = set()
    for a, b in product([0, 4], repeat=2):
        X = t.orbit(tuple(r + a for r in x))
        Y = t.orbit(tuple(r + b for r in y))
        vals.add(
            sum(
                (8 - t.c(w)) * (128 * ((-j) % 3) + raw(w, v))
                for j, (w, v) in enumerate(zip(X, Y))
            )
        )
    assert len(vals) == 1
    return vals.pop()


def panel():
    row = []
    X = d.rho(d.E)
    for i, e in product(range(4), range(2)):
        A = d.twist(X) if e else X
        B = d.image((0, 1, 1), 2, d.LABELS[i], e)
        AB = d.mul(A, B)
        h = d.tr(A) * d.tr(B) * d.tr(AB) + 2 * d.mixed(B, AB)
        assert all(scalar(k, e, i) == 4 * (128 * k + h) for k in range(3))
        row.append(h)
    assert row == [-32, 32, -32, 32, -16, 48, -48, 16]
    return row


def smith(M):
    return [
        abs(int(x)) for x in smith_normal_form(Matrix(M), domain=ZZ).diagonal() if x
    ]


def orders(row):
    x = [4 * a for a in row]
    basis = [[1] * 8, [0, 0, 32, 32, 0, 0, 0, 0], [0] * 4 + [8] * 4]
    # The shifted family uses a diagram-dependent offset 512*k, available in the spherical order.
    terms = []
    snap = []
    for j in range(6):
        terms.extend([[b * a**j for a, b in zip(x, v)] for v in basis])
        snap.append(smith(terms))
    assert snap[3] == snap[4] == snap[5]
    assert [3 * len(s) for s in snap] == [9, 18, 21, 24, 24, 24]
    M = lcm(*snap[3]) * 4
    assert M == 3 * 2**24
    return {
        "arithmetic_smith": snap,
        "multiplier": M,
        "dimensions": [3 * len(s) for s in snap[:4]],
    }


def run():
    data = panel()
    triple = [4 * (128 * k + v) for k in range(3) for v in data]
    single = [h + 128 * (j % 8 < 2) for j, h in enumerate(triple)]
    assert len(set(triple)) == 18 and len(set(single)) == 24
    return {
        "cubic": coordinates(),
        "H": data,
        "triple": triple,
        "triple_plus_place": single,
        "moments": orders(data),
    }

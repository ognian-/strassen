"""Integral values for one marked excursion triple over nine spherical systems."""

from collections import Counter
from itertools import combinations_with_replacement, product
from math import lcm

from sympy import Matrix
from sympy.matrices.normalforms import hermite_normal_form

from . import integral as i
from . import parity as p
from . import triality as t
from . import whittaker as w

POINTS = tuple(product(range(3), range(4), range(2)))
ONE = (1,) * 24


def mul(x, y):
    return tuple(a * b for a, b in zip(x, y, strict=True))


def rows(H):
    return [tuple(map(int, v)) for v in H.T.tolist()]


def basis(S):
    return hermite_normal_form(Matrix(sorted(set(S))).T)


def close(S):
    H = basis([ONE, *S])
    while True:
        N = basis(mul(x, y) for x, y in combinations_with_replacement(rows(H), 2))
        if H == N:
            return H
        H = N


def profile(H):
    rec = {"rank": H.cols, "smith": w.smith(H)}
    if H.cols == 24:
        prices = [lcm(*(int(v.q) for v in z)) for z in H.inv().T.tolist()]
        assert lcm(*prices) == rec["smith"][-1]
        rec.update(prices=prices, cost=lcm(*prices), index=int(H.det()))
    return rec


def frames():
    return [(p.rep(k, e, p.V), p.rep(k, e, p.total(p.W, p.B[r]))) for k, r, e in POINTS]


def triple():
    data = []
    for j in range(3):
        at = []
        for (k, r, e), (x, y) in zip(POINTS, frames(), strict=True):
            X, Y = t.orbit(x)[-j], t.orbit(y)[-j]
            Z = p.total(X, Y)
            v = t.mixed(Y, Z)
            h = t.integral(t.mul(t.mul(p.tr(X), p.tr(Y)), p.tr(Z)))
            assert v == (-16 if k == j else 8) * (-1) ** e
            assert 8 - t.c(X) == 4 * int(k == j)
            if k == j:
                assert h == 16 * (0, 0, 1, -1)[r]
            at.append((8 - t.c(X), v, h))
        data.append(tuple(zip(*at, strict=True)))
    return data


def orbit_sums():
    """Stabilizer correction for true integral orbit sums, using the earlier normal forms."""
    W = list(i.weights())
    ids = {i.key(x): n for n, x in enumerate(W)}
    ops = [[ids[i.key(u)] for u in i.action(x)] for x in W]
    tab = [[i.dot(x, r) for r in xy for x in W] for xy in frames()]
    owner = {}
    for a, b in product(range(256), repeat=2):
        if (a, b) in owner:
            continue
        O = set(zip(ops[a], ops[b], strict=True))
        v = tuple(
            sum((1, 0, -1, 0)[(h[j] + h[256 + k]) % 4] for j, k in O) for h in tab
        )
        for key in O:
            owner[key] = (len(O), v)
    tally = Counter()
    for a, b, n in i.normal_forms():
        m, v = owner[ids[i.key(a)], ids[i.key(b)]]
        assert n % m == 0
        r = tuple(t * (n // m) for t in v)
        assert all(r[j] == r[j + 2] for j in [0, 1, 8, 9, 16, 17])
        assert i.relation(tuple(r[j] for j in [0, 1, 8, 9, 16, 17]))
        tally[r] += 1
    assert sum(tally.values()) == 31494 and len(tally) == 192
    return tally


def spherical():
    return [
        tuple(32 * int(r == 1) for _, r, _ in POINTS),
        tuple(8 * int(r > 1) for _, r, _ in POINTS),
    ]


def families():
    data = triple()
    panel = w.panel()
    P = tuple(4 * panel[2 * r + e] for _, r, e in POINTS)
    reflection = tuple(P[j ^ 1] for j in range(24))
    raw = []
    separate = []
    reuse = []
    for a, v, h in data:
        raw.extend([v, h])
        separate.extend([mul(a, v), mul(a, h)])
        reuse.append(mul(a, mul(v, h)))
    return data, {
        "one": [P],
        "reflection": [P, reflection],
        "post": separate,
        "reuse": separate + reuse,
        "rotations": raw,
    }


def run():
    data, g = families()
    diagrams = [z[0] for z in data]
    sph = diagrams + spherical()
    prices = {}
    old = None
    for name in g:
        N = close(sph + g[name])
        if old is not None:
            assert all(v.is_Integer for v in N.inv() * old)
        prices[name] = profile(N)
        old = N
    regular = orbit_sums()
    H = basis(regular)
    assert H.cols == 18
    assert basis(mul(x, y) for x, y in combinations_with_replacement(rows(H), 2)) == H
    C = basis(mul(x, y) for x in rows(H) for y in [ONE, *spherical()])
    assert all(v.is_Integer for v in C.inv() * old)
    prices["regular"] = profile(C)
    assert [a["cost"] for a in prices.values()] == [
        3 * 2**24,
        2**18,
        2**14,
        2**12,
        2048,
        2048,
    ]
    return {
        "triple": data,
        "families": prices,
        "triple_only": profile(H),
        "orbit_frequencies": [[r, n] for r, n in sorted(regular.items())],
        "basis": rows(C),
    }

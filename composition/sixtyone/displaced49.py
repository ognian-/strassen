"""Surviving one deletion on all 49+21 products, with a thirteenth answer."""

from fractions import Fraction as Q
from itertools import combinations, product
from math import lcm

from ..fiftynine.polar import (
    Basis,
    S,
    base,
    interior,
    outer,
    phase,
    requested,
    sub,
    tau_set,
)
from .calibrations import save

W = requested(False)
J = requested(True)


def solver(V):
    b = Basis()
    for i, v in enumerate(V):
        d = dict(v)
        d[16 + i] = 1
        b.add(d)
    assert all(j < 16 for j in b.rows)

    def coord(v):
        d = dict(v)
        for j in sorted(b.rows):
            if d.get(j):
                sub(d, b.rows[j], d[j])
        assert all(j >= 16 for j in d)
        return tuple(-d.get(16 + i, 0) for i in range(len(V)))

    return coord


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def vec(d, n=4):
    return tuple(int(d.get(i, 0)) for i in range(n))


def dyad(a, b):
    return tuple(x * y for x in a for y in b)


def deck(t, change=False):
    intro = interior(t)
    if change:
        assert t == tau_set[1]
        slots = [outer(*phase(*S[s], x, 1)) for s, x in ((0, 1), (0, 2), (1, -2))]
        intro = [(b, tuple(map(int, solver(base + J)(b)[7:]))) for b in slots]
    Z = [z for _, z in intro]
    H = base + [w for w, _ in intro]
    pos = solver(base + J)
    for w, z in intro:
        assert pos(w)[7:] == z
    U = [(1, 0), (0, 1), (1, 1), (1, -1), (1, 2), (2, 1), (1, -2), (2, -1)]
    asks = [(a, b, dyad(a, b), dot(t, dyad(a, b))) for a, b in product(U, repeat=2)]
    asks = [row for row in asks if row[-1]]
    ordinary = [pos(v)[:7] for v in W]
    candidates = []
    for s, x in ((0, 0), (0, 1), (0, -1), (1, 0), (2, 0), (5, 1)):
        L, R = phase(*S[s], x, 1)
        g = outer(L, R)
        old = pos(g)
        z = old[7:]
        if not (d := dot(t, z)):
            continue
        coord = solver(H + [g])
        Y = [coord(e) for e in J]
        for u, v, w, q in asks:
            r = tuple(dot(w, p) for p in zip(*Y, strict=True))
            if not all(r[7:]):
                continue
            assert r[-1] * d == q
            ordinary_w = [dot(w, p) for p in zip(*ordinary, strict=True)]
            for a in (0, -1, 1, -2, 2, -3, 3):
                f = [b + a * j for b, j in zip(r[:7], ordinary_w, strict=True)] + list(
                    r[7:]
                )
                if not all(f):
                    continue
                h = max(abs(i) for i in (*u, *v, a))
                D = lcm(*(Q(b).denominator for b in f))
                A = [int(D * b) for b in f]
                candidates.append(
                    (
                        (sum(map(abs, A)) + D, h, s, x, a, u, v),
                        A,
                        D,
                        z,
                        old[:7],
                        vec(L),
                        vec(R),
                    )
                )
    return min(candidates), H, Z, ordinary


def compose(u, v, a=None):
    """Two products on a rank-one output functional. Right multiplier aI+J or I."""
    M = (1, 0, 0, 1) if a is None else (a, -1, 1, a)
    return [
        (dyad(u, e), dyad(M[2 * k : 2 * k + 2], v))
        for k, e in enumerate(((1, 0), (0, 1)))
    ]


OUT = ((1, 1), (1, 2))
OUTER = compose(*OUT)


def line(C, X):
    return [int(dot(C, q)) for q in zip(*X, strict=True)]


def merge(A, B):
    return [(dyad(a, c), dyad(b, d)) for (a, b), (c, d) in product(A, B)]


def shift(A):
    H = [(-1, 1, 1, 1), (-1, -1, 1, -1), (-1, 1, -1, -1), (-1, -1, -1, 1)]
    return [tuple(line(h, K) for K in zip(*A, strict=True)) for h in H]


def incidence(A):
    def row(p):
        return {
            (4 * (a // 4) + b // 4) * 16 + 4 * (a % 4) + b % 4: x * y
            for a, x in enumerate(p[0])
            for b, y in enumerate(p[1])
            if x * y
        }

    return [row(p) for p in A]


def sparse(C, V):
    out = {}
    for c, v in zip(C, V, strict=True):
        if c:
            sub(out, v, -c)
    return out


def verify(H, Z, ordinary, new, parity, extra=None):
    # Old addresses ordered by the outer slot first, then the ten inner slots.
    orig = [outer(a, b, 16) for a, b in product(base, H)]
    bought = incidence(new)
    rows = orig + bought
    assert len(parity) == len(rows)
    assert all(parity) and not sparse(parity, rows)
    assert Basis().include(rows) == len(rows) - 1
    pos = solver(base + J)
    answer = []

    def record(left, right, coeff, tail=()):
        d = tuple(map(int, coeff + tail + (0,) * (len(new) - len(tail))))
        assert sparse(d, rows) == outer(left, right, 16)
        answer.append(d)

    for i, j in product(range(4), repeat=2):
        record(W[i], W[j], dyad(ordinary[i], ordinary[j] + (0,) * 3))
    for j in range(3):
        q = pos(H[7 + j])[:7]
        coeff = tuple(-x for x in q) + tuple(int(k == j) for k in range(3))
        for i in range(4):
            record(W[i], sparse(Z[j], J), dyad(ordinary[i], coeff))
    C = line(dyad(*OUT), ordinary)
    if extra:
        z, q = extra
        record(
            sparse(dyad(*OUT), W),
            sparse(z, J),
            dyad(C, tuple(-x for x in q) + (0,) * 3),
            (1, 1),
        )
    # Every old slot occurs in an old required answer.
    assert all(any(e[j] for e in answer[:28]) for j in range(70))
    assert all(int(x) == x for x in parity)
    parity = list(map(int, parity))
    costs = []
    for j, a in enumerate(parity):

        def price(d, j=j, a=a):
            if not d[j]:
                return Q(sum(map(abs, d))), 1
            r = [x * a - d[j] * y for x, y in zip(d, parity, strict=True)]
            from math import gcd

            return Q(sum(map(abs, r)), abs(a)), abs(a) // gcd(*r, a)

        F = [price(d) for d in answer]
        v, i = max((v, i) for i, (v, h) in enumerate(F))
        costs.append([str(v), i, lcm(*(h for v, h in F))])
    return {
        "terms": new,
        "parity": parity,
        "prices": costs,
        "multiplier": lcm(*(d[2] for d in costs)),
        "peak": str(max(Q(d[0]) for d in costs)),
        "clean": max(sum(map(abs, r)) for r in answer),
        "height": max(abs(v) for p in new for g in p for v in g),
    }


def evidence(t, control, change=False):
    ((_, _, s, x, a, u, v), A, D, z, q, L, R), H, Z, ordinary = deck(t, change)
    C = line(dyad(*OUT), ordinary)
    assert all(C)
    qr = merge(OUTER, compose(u, v, a))
    first = merge(OUTER, [(L, R)])
    parity = tuple(4 * y for y in dyad(C, A[:10])) + (4 * A[10],) * 2 + (-D,) * 4
    main = verify(H, Z, ordinary, first + shift(qr), parity, (z, q))
    main["witness"] = [s, x, a, u, v, A, D, list(map(int, z))]
    parity = dyad(C, A[:10]) + (A[10],) * 2 + (-D,) * 4
    separated = verify(H, Z, ordinary, first + qr, parity, (z, q))
    if change:
        p = phase(*S[2], -2, 1)
        F = solver(H)(outer(*p))
        small = merge(OUTER, [(vec(p[0]), vec(p[1]))])
        parity = dyad(C, F) + (-1, -1)
    else:
        a, u, v = control
        f = {}
        for w, e, b in zip(dyad(u, v), J, W, strict=True):
            sub(f, e, -w)
            sub(f, b, -w * a)
        F = solver(H)(f)
        D = lcm(*(Q(c).denominator for c in F))
        small = shift(merge(OUTER, compose(u, v, a)))
        parity = tuple(4 * D * y for y in dyad(C, F)) + (-D,) * 4
    protect = verify(H, Z, ordinary, small, parity)
    protect["inner"] = list(map(str, F))
    return [t, Z, protect, main, separated]


def square():
    def wedge(u, v):
        return {
            j: u.get(a, 0) * v.get(b, 0) - u.get(b, 0) * v.get(a, 0)
            for j, (a, b) in enumerate(combinations(range(4), 2))
        }

    images = [
        outer(wedge(u, v), wedge(x, y), 6) for (u, x), (v, y) in combinations(S, 2)
    ]
    assert Basis().include(images) == 21
    return [sum(int(v != 0) for v in r.values()) for r in images]


def run():
    controls = [
        (0, (1, -2), (2, 1)),
        (0, (1, -2), (2, -1)),
        (-2, (0, 1), (0, 1)),
        (0, (1, 0), (1, -1)),
        (0, (1, -2), (1, 0)),
    ]
    rows = [evidence(t, c) for t, c in zip(tau_set, controls, strict=True)]
    return {
        "fixed": rows,
        "variable": evidence(tau_set[1], None, True),
        "wedge": square(),
    }


if __name__ == "__main__":
    save(run())

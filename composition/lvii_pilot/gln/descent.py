"""An arithmetic extension of the geometric 32-element cover, and eight parameters."""

from collections import Counter
from itertools import product

from .excursion import G, I, both, det, joint, mixed, mul, plane, rho, twist

P = (1, 0, 3, 2)
W = (3, 4, 1, -2, 7, -8, 5, 6)
TAU = rho((0, 0, 1))
ONE = (0, 0, 0)
E = (1, 0, 0)


def inverse(A):
    B = [0] * 8
    for i, x in enumerate(A, 1):
        B[abs(x) - 1] = i if x > 0 else -i
    return tuple(B)


def exp(A, j):
    B = I
    for _ in range(j):
        B = mul(B, A)
    return B


def cnj(M, A):
    return mul(mul(M, A), inverse(M))


def tr(A):
    return sum(int(i == x) - int(i == -x) for i, x in enumerate(A, 1))


def weight(u, t):
    return sum((plane(j, 2 * ((u >> j) & 1) + t, False) for j in range(4)), ())


def pi(u, t):
    return (u if u < 8 else u ^ 15) + 8 * t


def C(i):
    return weight(i % 8, i // 8)


def alpha(i):
    t = i // 8
    u = sum((((i % 8) >> j) & 1) << k for k, j in enumerate(P)) ^ (9 * t)
    return pi(u, t)


def theta(g):
    a, b, e = g
    return -b % 4, a, e


LABELS = (0, 1, 8, 9)


def image(g, j, label, bar=False):
    a = mul(rho(g), exp(mul(C(label), W), j))
    return twist(a) if bar else a


def split(A):
    # All matrices in all eight images have order dividing four.
    assert exp(A, 4) == I
    r = tr(mul(A, A))
    real = (8 + r) // 2
    assert real > 0
    return (real + abs(tr(A))) // 2, (real - abs(tr(A))) // 2, (8 - real) // 2


def profiles():
    U = tuple(product(G, range(4)))
    assert det(W) == 1 and mul(W, W) == TAU and exp(W, 4) == I
    assert all(cnj(W, rho(g)) == rho(theta(g)) for g in G)
    for i in range(16):
        for g in G:
            assert cnj(C(i), rho(g)) in both(rho(g))
        assert cnj(W, C(i)) in both(C(alpha(i)))
        for j in range(16):
            assert mul(C(i), C(j)) in both(C(i ^ j))
    B = {i ^ alpha(i) for i in range(16)}
    assert sorted(B) == [i for i in range(16) if alpha(i) == i] == [0, 3, 5, 6]
    assert len({i ^ j for i in LABELS for j in B}) == 16
    data = {}
    for i in LABELS:
        A = mul(C(i), W)
        assert exp(A, 4) in both(I)
        assert mul(exp(A, 2), TAU) in both(C(i ^ alpha(i)))
        for g in G:
            assert cnj(A, rho(g)) in both(rho(theta(g)))
        rows = tuple(split(image(g, j, i)) for g, j in U)
        assert rows == tuple(split(image(g, j, i, True)) for g, j in U)
        for t in B:
            assert rows == tuple(split(image(g, j, i ^ t)) for g, j in U)
        data[i] = rows
    assert data[8] == data[9] and len(set(data.values())) == 3
    assert {v[j] for v in data.values() for j in range(1, len(U), 2)} == {(2, 2, 2)}
    assert max(len(set(r)) for r in zip(*data.values())) == 2
    kers = [sum(1 for g, j in U if image(g, j, i) in both(I)) for i in LABELS]
    assert kers == [2, 2, 1, 1]
    return {
        "B": sorted(B),
        "kernels": kers,
        "class_counts": [
            [[list(x), n] for x, n in sorted(Counter(v).items())] for v in data.values()
        ],
    }


def mod_mat(H):
    return tuple((j % 8) for j in H)


# Other basis for verifying conjugators. Each row gives the source plane,
# rotation in units of pi/4, and whether to apply complex conjugation first.
ID = (0, 1, 2, 3)


def comp(X, Y):
    p, h, s = X
    q, k, t = Y
    return (
        tuple(q[i] for i in p),
        mod_mat([h[j] + (-1) ** ((s >> j) & 1) * k[i] for j, i in enumerate(p)]),
        s ^ sum(((t >> i) & 1) << j for j, i in enumerate(p)),
    )


def equal(X, Y):
    return (
        X[0] == Y[0]
        and X[2] == Y[2]
        and {(i - j) % 8 for i, j in zip(X[1], Y[1])} in ({0}, {4})
    )


def rot(a, b, e=0):
    return ID, mod_mat([a, b, a + b, a - b]), 15 * e


def coord(g):
    a, b, e = g
    return rot(2 * a, 2 * b, e)


def packed(i):
    return ID, mod_mat([4 * (((i % 8) >> j) & 1) + 2 * (i // 8) for j in range(4)]), 0


def odd(g, i):
    return comp(coord(g), comp(packed(i), (P, (0, 0, 0, 0), 9)))


def witness(x, y):
    # Y has arithmetic degree one. X is geometric.
    a, b, e = x
    c, d, f = y
    if not e:
        return ID, (2, 2 * (-1) ** f, 0, 0), 0
    u, v = 2 * c - a - (-1) ** f * b, 2 * d - b + (-1) ** f * a
    if u % 4 == 0 and v % 4 == 0:
        return None
    if u % 2:
        change = f ^ (u % 4 != v % 4)
        g = ID, (2, 2 + 4 * f, 2, 2 + 4 * change), 12
    elif u % 4 != v % 4:
        g = ID, (0, 2 * (u % 4), 0, 0), 3
    else:
        change = f ^ (((u - v) // 4) % 2)
        g = P, (2, 2 + 4 * change, 2, 2 + 4 * f), 5
    return comp(rot(a, b), comp(g, rot(-a, -b)))


def even(x, y):
    # Degree 0 and degree 2 rotations, both without a reflection.
    a, b, _ = x
    c, d, _ = y
    if (a * d - b * c) % 2 == 0:
        j = next(i for i in range(3) if coord(x)[1][i] % 4 == coord(y)[1][i] % 4 == 0)
        return ID, (0,) * 4, 1 << j
    if a % 2 and b % 2:
        return ID, (0,) * 4, 12
    return (0, 1, 3, 2), (0,) * 4, 0 if a % 2 else 12


def obstruction():
    stats = Counter()
    for x, y in product(G, repeat=2):
        X, Y, Z = coord(x), odd(y, 8), odd(y, 9)
        U = witness(x, y)
        if U is None:
            # At the unshifted parameter X is an involution commuting
            # with Y0, whose +1-eigenspace has dimension two.
            A, H = rho(x), image(y, 1, 0)
            assert mul(A, H) == mul(H, A) and split(H) == (2, 2, 2)
            stats["odd_commute"] += 1
        else:
            assert U[2] in (0, 3, 5, 12)
            assert equal(comp(U, X), comp(X, U))
            assert equal(comp(U, Y), comp(Z, U))
            stats["odd_change"] += 1
        if x[2] or y[2]:
            stats["even_reflect"] += 1
            continue
        T = even(x, y)
        Y = coord(y)
        Z = comp(packed(3), Y) if T[2] in (0, 12) else Y
        assert equal(comp(T, X), comp(X, T))
        assert equal(comp(T, Y), comp(Z, T))
        stats["even_dependent" if T[2] not in (0, 12) else "even_change"] += 1
    assert stats == {
        "odd_commute": 64,
        "odd_change": 960,
        "even_reflect": 768,
        "even_dependent": 160,
        "even_change": 96,
    }
    return stats


def marked(label, orientation):
    A, B, C1, D1 = [
        image(g, j, label, orientation)
        for g, j in [(ONE, 1), ((0, 0, 1), 1), (E, 1), (ONE, 2)]
    ]
    X, Z, Y = [mul(t, inverse(A)) for t in (B, C1, D1)]

    def read(X, Y, Z):
        return tr(mul(X, mul(Y, Y))) ** 2, mixed(Y, mul(X, Y)), joint(Z, cnj(Y, Z))

    out = read(X, Y, Z)
    for x, y, z in product(both(X), both(Y), both(Z)):
        assert read(x, y, z) == out
    return out


def cert():
    M = [marked(i, j) for i in LABELS for j in (0, 1)]
    assert len(set(map(sum, M))) == 8
    assert [r[:2] for r in M[::2]] == [(64, 0), (0, 0), (0, 16), (0, -16)]
    return M


def legendre(a, b):
    # F_289 = F_17[D]/(D^2-3). The square test is the norm to F_17.
    return pow((a * a - 3 * b * b) % 17, 8, 17)


def tm(u, v):
    a, b = u
    c, d = v
    return (a * c + 3 * b * d) % 17, (b * c + a * d) % 17


def tp(u, h):
    t = (1, 0)
    while h:
        if h % 2:
            t = tm(u, t)
        u = tm(u, u)
        h //= 2
    return t


def quartic(c, z):
    x, y = c
    r = tm(((x - z) % 17, y), tp(((x + z) % 17, y), 287))
    return [(1, 0), (4, 0), (16, 0), (13, 0)].index(tp(r, 72))


def cycles():
    # A good degree-two closed point is represented by a+bD, 1<=b<=8.
    # For nonsquare t, take s=lambda*c and work entirely in F_289.
    T = {}
    rational = {}
    for i in range(1, 17):
        e = int(pow(i, 8, 17) == 16)
        m = int(pow((i * i - 3) % 17, 8, 17) == 16)
        rational.setdefault(f"{e}{m}", []).append(i)
    for a, b in product(range(17), repeat=2):
        c = a, b
        t = tm((0, 1), tm(c, c))
        if not (1 <= t[1] <= 8) or t == (0, 1):
            continue
        X, Y = quartic(c, 1), quartic(c, 13)
        assert legendre(*t) == 16
        T.setdefault(t, []).append((X, Y, 1))
    v = {}
    for x, y in product(range(17), range(1, 9)):
        if (x, y) == (0, 1):
            continue
        if legendre(x, y) == 1:
            # Frob is delta(a,b) r^2. Only parities of (a,b) matter.
            i, j = [int(legendre(x, y + t) == 16) for t in (-1, 1)]
            for a, b in product((i, i + 2), (j, j + 2)):
                T.setdefault((x, y), []).append((a, b, 0))
            v.setdefault(f"{i}{j}", []).append([x, y])
    assert len(T) == 135
    assert (0, 0, 0) in T[2, 1]
    assert (0, 0, 1) in T[0, 3]
    assert (2, 2, 1) in T[13, 8]
    table = {}
    for t, r in sorted(T.items()):
        rows = {tuple(tr(image(g, 2, i)) ** 2 for i in LABELS) for g in r}
        assert len(rows) == 1
        table.setdefault(str(list(rows.pop())), []).append(t)
    return {
        "rational": rational,
        "quadratic_reflections": {key: len(z) for key, z in v.items()},
        "quadratic_squared_traces": {
            key: {"count": len(z), "sample": z[:2]} for key, z in table.items()
        },
    }


def run():
    return {
        "systems": profiles(),
        "places": cycles(),
        "triple_cases": obstruction(),
        "four_legs": cert(),
    }

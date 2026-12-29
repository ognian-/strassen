"""A sharp scalar lift to GSO8, lift-sensitive excursions and the effect of one quadratic twist."""

from collections import Counter
from itertools import product

from . import descent as d
from .excursion import pf, skew, times

T = (0, 0, 1)
E2 = (0, 1, 0)
XI = (0, 4)
AR = tuple(product(d.G, range(4)))


def act(g, j):
    for _ in range(j):
        g = d.theta(g)
    return g


def on_base(x, y):
    (g, j), (h, r) = x, y
    return times(g, act(h, j)), (j + r) % 4


def multiply(x, y):
    (g, j, k), (h, r, m) = x, y
    return (*on_base((g, j), (h, r)), (k + pow(17, j, 32) * m) % 32)


def projectors():
    ordinary = {a: d.image(*a, 0) for a in AR}
    for x, y in product(AR, repeat=2):
        assert d.mul(ordinary[x], ordinary[y]) == ordinary[on_base(x, y)]
    return ordinary


def repr_key(i, z):
    g, r, k = z
    a = d.image(g, r, i)
    m = k * (i // 8)
    return m % 16, a if m < 16 else d.both(a)[1]


def lift_check():
    projectors()
    images = {}
    for i in d.LABELS:
        R = {x: d.image(*x, i) for x in AR}
        cnt = 0
        for x, y in product(AR, repeat=2):
            s = (i // 8) * x[1] * y[0][2] % 2
            cnt += s
            assert d.mul(R[x], R[y]) == d.both(R[on_base(x, y)])[s]
        Z = [(g, j, m) for g, j in AR for m in range(g[2], 32, 2)]
        H = {repr_key(i, z) for z in Z}
        P = {min(d.both(a)) for a in R.values()}
        B = {(2 * k * (i // 8)) % 32 for g, j, k in Z}
        images[i] = {
            "projection": len(P),
            "lift": len(H),
            "multiplier": len(B),
            "negative": cnt,
        }
    assert [r["lift"] for r in images.values()] == [64, 64, 2048, 2048]
    # The commutator forces X^16=-1 in a tame lift. Verify the smallest scalar order.
    assert [n for n in range(1, 33) if n % 2 == 0 and 16 % n == n // 2] == [32]
    return images


def calibration():
    assert d.tp(XI, 16) == (16, 0)
    assert d.tp(XI, 9) == (0, 1)
    assert d.tp((2, 1), 9) == (16, 0)
    assert d.tp((3, 2), 9) == XI
    z = (3, 3)
    assert d.tm((0, 1), d.tp(z, 2)) == (3, 2)
    assert (d.quartic(z, 1), d.quartic(z, 13)) == (0, 1)
    assert d.cycles()["rational"]["11"][0] == 3
    # Trace of a single unbased degree-two lift at T=3+2D_0.
    single = [(d.tr(d.image((0, 1, 1), 2, i)), i // 8) for i in d.LABELS]
    assert single == [(2, 0), (-2, 0), (2, 1), (-2, 1)]
    return single


def pf31(A, B):
    V = skew(A, False)
    W = skew(B, False)

    def val(t):
        return pf(
            [
                [x + t * y for x, y in zip(r, s, strict=True)]
                for r, s in zip(V, W, strict=True)
            ]
        )

    x = 8 * (val(1) - val(-1)) - (val(2) - val(-2))
    assert x % 12 == 0
    return x // 12


def panel():
    out = []
    for i, j in product(d.LABELS, range(2)):
        A, B, F = [
            d.image(g, h, i, j) for g, h in [(d.ONE, 1), ((1, 0, 1), 1), (d.ONE, 2)]
        ]
        X, Y = d.mul(B, d.inverse(A)), d.mul(F, d.inverse(A))
        Z = d.mul(X, d.exp(Y, 2))
        H = pf31(Z, d.cnj(Y, Z))
        p = (9 + 16 * 2) * (i // 8) % 32
        row = [0] * 16
        for a, b in [(d.tr(Z), p), (H, 4 * p)]:
            row[b % 16] += (-1) ** (b // 16) * a
        out.append(
            {
                "lift": i,
                "orientation": j,
                "phase": p,
                "trace": d.tr(Z),
                "polar": H,
                "scalar": row,
            }
        )
    assert len({tuple(r["scalar"]) for r in out}) == 8
    assert [r["polar"] for r in out[::2]] == [16, 16, -16, -16]
    return out


def ambiguity():
    # Keep the actual sign in the projective three-leg proof. One global
    # quadratic character is sufficient, conditional on which pair is queried.
    stats = Counter()
    for x, y in product(d.G, repeat=2):
        X = d.coord(x)
        U = d.witness(x, y)
        if U is not None:
            Y, Z = d.odd(y, 8), d.odd(y, 9)
            assert d.comp(U, Y) == d.comp(Z, U)
            eps = int(d.comp(U, X) != d.comp(X, U))
            assert not eps or x[2]
            if eps and y[2]:
                U = d.comp(d.packed(5), U)
            for V, W, a in [(X, X, x[2]), (Y, Z, y[2])]:
                target = d.comp(W, U)
                if eps and a:
                    target = d.comp((d.ID, (4,) * 4, 0), target)
                assert d.comp(U, V) == target
            stats["odd_shift" if eps else "odd_exact"] += 1
        else:
            stats["odd_orientation"] += 1
        if x[2] or y[2]:
            stats["even_orientation"] += 1
            continue
        U = d.even(x, y)
        if U[2] not in (0, 12):
            stats["even_orientation"] += 1
            continue
        Y = d.coord(y)
        Z = d.comp(d.packed(3), Y)
        assert d.comp(U, X) == d.comp(X, U)
        assert d.comp(U, Y) == d.comp((d.ID, (4,) * 4, 0), d.comp(Z, U))
        stats["even_shift"] += 1
    assert stats == {
        "odd_orientation": 64,
        "odd_exact": 640,
        "odd_shift": 320,
        "even_orientation": 928,
        "even_shift": 96,
    }
    return stats


def run():
    return {
        "groups": lift_check(),
        "degree_two": calibration(),
        "three_legs": panel(),
        "one_bit": ambiguity(),
    }

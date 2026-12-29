"""Divisor characters, rank-four complement and curve counts of the marked K3s.

The calculations use the models in Works 43901 and 44001. No undocumented
data files, reduction or oracle for the old geometric identification are used.
"""

import hashlib
from collections import Counter
from itertools import product

import numpy as np
from sympy import Rational, cancel, discriminant, primerange, symbols

HISTORICAL = {
    "43901": "d19170b75258e5af2608715b49d7be4fa8586196a157030545c608a44dcc2d76",
    "44001": "bf2b70bf6c9ceeb7bf3aa0a5dbc01b315c27e2243ae4fc4d1cab1f0cf414f90d",
    "44201": "7ccfc620f3aa34205feb97cc86a938fc7a2588adc57ce872640863efcbd20606",
}


def old_panel(root):
    for k, digest in HISTORICAL.items():
        assert (
            hashlib.sha256((root / f"work-{k}.md").read_bytes()).hexdigest() == digest
        )
    return list(HISTORICAL)


def algebra():
    a, z, x, t = symbols("a z x t")
    d = a * a - 1
    h = a * a + 1
    w2 = z**6 + 2 * h / d * z**3 + 1
    base = d * z**3 + h
    B = base**2 - 4 * a * a
    assert cancel(B - d**2 * w2) == 0
    tx = -B * z * z * x
    for k in (-1, 1 / d**2):
        ty2 = B**2 * d**2 * z**6 * w2 * (k * d**2 - x**3)
        assert cancel(ty2 - tx**3 - k * B**3 * (base - h) ** 2) == 0

    def e(v):
        return v**3 + 9 * v**2 - 24 * v / d + 16 / d**2

    assert cancel(e(4 * z / (d * (1 + z) ** 2)) - 16 * w2 / (d**2 * (1 + z) ** 6)) == 0
    assert cancel(e(x) - (4 / d - 3 * x) ** 2 - x**3) == 0
    assert cancel(discriminant(e(x), x) + 6912 * a**2 / d**4) == 0
    j = cancel((16 * (81 + 72 / d)) ** 3 / (16 * discriminant(e(x), x)))
    assert cancel(j + 27 * d * (9 * a * a - 1) ** 3 / (a * a)) == 0
    u, v = a - 1, a + 1
    root = -3 - (3 * a - 1) * t / u - (3 * a + 1) / (v * t)
    assert cancel(e(root).subs(a, (1 + t**3) / (1 - t**3))) == 0
    fx = x**3 + 12 * x**2 - 48 * x / d + 64 / d**2
    assert (
        cancel(
            fx.subs(x, x - 4)
            - x**3
            + 48 * a * a * x / d
            - 64 * a * a * (2 * a * a - 1) / d**2
        )
        == 0
    )
    assert cancel(2 * e(x) * e(x).diff(x, 2) - e(x).diff(x) ** 2 - 3 * x * fx) == 0
    return {
        "j_at_2": str(j.subs(a, 2)),
        "j_at_one_third": str(j.subs(a, Rational(1, 3))),
    }


def char(x, y, k, e):
    # x,y are translations of cube-root labels for a-1,a+1.
    # k records the action on the cube roots of unity and e on i.
    def S(w):
        return sum((k * t + w - t) % 3 == 0 for t in range(3)) - 1

    U, V, R = S(x), S(y), S(x - y)
    assert k * R == R
    return 11 + 3 * e + U + V, 14 + 2 * R, 8 + 2 * k + 4 * R


def elements():
    payload = []
    for g in product(range(3), range(3), (-1, 1), (-1, 1)):
        x, y, k, e = g
        Y, T, K = char(*g)
        third = ((2 + k) * x % 3, (2 + k) * y % 3, k, e)
        y3, t3, k3 = char(*third)
        full = (x, y, k, e) == (0, 0, 1, 1)
        assert (Y == K and y3 == k3) == full
        assert (abs(Y - K) <= (4 if k == 1 else 0) and abs(y3 - k3) <= 4) == full
        assert (abs(T - K) <= 4) == (T == K) == (k == 1 and x == y)
        assert (Y == T) == (e == 1 and (k == -1 or (x + y) % 3 == 0))
        payload.append({"g": g, "trace": [Y, T, K], "cube": [y3, t3, k3]})
    return payload


class Field:
    """Small prime fields and extensions, with direct polynomial multiplication."""

    def __init__(self, p, m=1):
        self.p = p
        self.q = q = p**m
        r = np.arange(q)
        self.r = r
        basis = p ** np.arange(m)
        dig = r[:, None] // basis % p
        self.add = (dig[:, None, :] + dig[None, :, :]) % p @ basis
        self.neg = (-dig % p) @ basis
        if m == 1:
            self.mul = r[:, None] * r % p
        else:
            # T²=2 or 3, T³=−T−1 or 2, T⁴=2. Check fieldhood below.
            rhs = {
                (5, 2): (2, 0),
                (7, 2): (3, 0),
                (5, 3): (-1, -1, 0),
                (7, 3): (2, 0, 0),
                (5, 4): (2, 0, 0, 0),
            }[p, m]
            A = np.zeros((2 * m - 1, q, q), int)
            for i, j in product(range(m), repeat=2):
                A[i + j] += dig[:, i, None] * dig[:, j]
            for i in range(2 * m - 2, m - 1, -1):
                for j, u in enumerate(rhs):
                    A[i - m + j] += u * A[i]
            self.mul = np.einsum("ijk,i->jk", A[:m] % p, basis)
        assert np.all((self.mul[1:] == 1).sum(axis=1) == 1)
        self.inv = np.argmax(self.mul == 1, axis=1)
        self.square = self.mul[r, r]
        self.cube = self.mul[r, self.square]
        self.chi = np.bincount(self.square, minlength=q) - 1
        self.nroots = np.bincount(self.cube, minlength=q)
        self.cubic_sum = self.chi[self.add[self.cube[:, None], r]].sum(axis=0)
        assert self.cubic_sum[0] == 0

    def sample(self, a):
        p, q, r = self.p, self.q, self.r
        b, m, n = self.add, self.mul, self.neg
        sq, cbr = self.square, self.cube
        U = b[a, n[1]]
        V = b[a, 1]
        D = m[U, V]
        h = b[1, sq[a]]
        ratio = m[U, self.inv[V]]
        assert a * D != 0 and D == b[sq[a], n[1]]
        ep = b[
            b[cbr, m[9 % p, sq]],
            b[m[m[(-24) % p, self.inv[D]], r], m[16 % p, self.inv[sq[D]]]],
        ]
        ap = -self.chi[ep].sum()
        # Explicit bijection even in the CM parameter tests.
        roots = r[cbr == ratio]
        lab = b[
            n[3 % p],
            b[
                n[m[m[b[m[3, a], n[1]], self.inv[U]], roots]],
                n[m[m[b[m[3, a], 1], self.inv[V]], self.inv[roots]]],
            ],
        ]
        assert sorted(lab) == list(r[ep == 0])
        em = b[1, n[cbr]]
        am = -self.chi[em].sum()
        torsion = (1 + (ep == 0).sum()) * (1 + (em == 0).sum())
        K = (
            (q + 1 - ap) * (q + 1 - am) + (q + 1 + ap) * (q + 1 + am)
        ) // 2 + q * torsion
        nr, e = self.nroots, self.chi[n[1]]
        TY = 6 + nr[U] + nr[V] + 3 * (1 + e)
        TT = 12 + 2 * nr[ratio]
        TK = 2 + torsion
        assert TK == 8 + 2 * self.chi[n[3 % p]] + 4 * (nr[ratio] - 1)
        assert K == 1 + q**2 + q * TK + ap * am

        # Direct affine point counts and the exceptional component contribution
        # for each singular fibre. Start with a projective cubic at each base point.
        d = b[sq, n[m[4 % p, sq[a]]]]
        e0 = b[r, n[h]]
        sides = []
        for k, T in [(n[1], TY), (self.inv[sq[D]], TT)]:
            B = m[k, m[cbr[d], sq[e0]]]
            assert (B == 0).sum() == 3
            split = 0
            for v in (m[2, a], n[m[2, a]]):
                lead = m[k, m[cbr[m[2, v]], sq[e0[v]]]]
                split += 1 + nr[n[lead]]
            iv = 1 + self.chi[m[k, cbr[d[h]]]]
            star = 4 + 2 * self.chi[k]
            assert split + iv + star + 2 == T
            surface = (q + 1) ** 2 + self.cubic_sum[B].sum() + q * (split + iv + star)
            tr = -self.chi[b[m[k, sq[D]], n[cbr]]].sum()
            assert surface == 1 + q * q + q * T + ap * tr, (p, q, a, k, T, surface, tr)
            sides.append((surface, tr))
        assert sides[1][1] == am
        return tuple(
            map(
                int,
                (q, a, TY, TT, TK, ap, sides[0][1], am, sides[0][0], sides[1][0], K),
            )
        )


def counts():
    obs = []
    for p, m in [(p, 1) for p in primerange(5, 44)] + [
        (5, 2),
        (7, 2),
        (5, 3),
        (7, 3),
        (5, 4),
    ]:
        k = Field(p, m)
        labels = set(range(k.q)) - {0, 1, p - 1} if m <= 2 else {2, 3, pow(3, -1, p)}
        for a in sorted(labels):
            obs.append(k.sample(a))
    selected = [v for v in obs if v[1] == 2]
    assert selected[0][2:5] == (14, 14, 6) and selected[0][-3:] == (96, 96, 56)
    return {
        "columns": [
            "q",
            "a",
            "T_Y",
            "T_Ytw",
            "T_K",
            "E+",
            "E_Y",
            "E-",
            "Y",
            "Ytw",
            "K",
        ],
        "a2": selected,
        "all": obs,
        "distinct_counts": dict(Counter(len(set(v[-3:])) for v in obs)),
    }


def run():
    return {"identities": algebra(), "actions": elements(), "counts": counts()}

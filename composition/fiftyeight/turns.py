"""A real rotation installation deforming all nine exceptional lines."""

from fractions import Fraction as F
from itertools import combinations
from math import prod

import numpy as np

from ..fiftyseven.contextdate import LINES


def enclosures():
    brackets = [(1, 2), (-1, F(-1, 2)), (F(-1, 2), 0)]
    roots = []
    for a, b in brackets:
        a, b = F(a), F(b)
        for _ in range(24):
            c = (a + b) / 2

            def cubic(t):
                return t**3 - t - F(1, 4)

            assert cubic(a) * cubic(b) < 0
            if cubic(a) * cubic(c) < 0:
                b = c
            else:
                a = c
        roots.append((a, b))
    # Bounds for Im((1+2i) omega^k) with omega positive imaginary.
    assert 1732050**2 < 3 * 10**12 < 1732051**2
    l, r = F(1732050, 2000000), F(1732051, 2000000)
    weights = [(F(2), F(2)), (l - 1, r - 1), (-1 - r, -1 - l)]
    intervals = []
    for name in LINES:
        lo = hi = F(0)
        for x in name:
            k, j = divmod(ord(x) - 97, 3)
            ends = [w * t * t * F(4, 3) for w in weights[k] for t in roots[j]]
            lo += min(ends)
            hi += max(ends)
        assert lo * hi > 0
        intervals.append([name, lo, hi])
    return roots, intervals


def root(t, k, e):
    w = complex(-0.5, 3**0.5 / 2)
    x = w**k / t
    for _ in range(7):
        z = x.conjugate() - 1 / x + x * x / 4 - e * (1 + 2j)
        a = 1 / (x * x) + x / 2
        # Solve a dx + conjugate(dx) = z.
        x -= (a.conjugate() * z - z.conjugate()) / (abs(a) ** 2 - 1)
    assert abs(x.conjugate() - 1 / x + x * x / 4 - e * (1 + 2j)) < 1e-12
    return x


def real(v):
    return np.concatenate([v.real, v.imag], axis=0)


def installation(ts, e):
    x = np.array([root(t, k, e) for k in range(3) for t in ts])
    z = 1 / x
    lam = np.array([u * u / prod(u - v for v in z if v != u) for u in z])
    D = np.array([lam * z**i * z.conj() ** j for i in range(3) for j in range(3)])
    E = real(np.array([lam * z ** (i + j) for i in range(3) for j in range(3)]))
    R = np.array([np.ones(9), x.real, x.imag]).T
    assert np.linalg.norm(E @ R) < 1e-11
    assert np.linalg.matrix_rank(D) == 9
    assert np.linalg.matrix_rank(E, tol=1e-10) == 6
    failed = []
    sizes = []
    for omitted in combinations(range(9), 3):
        name = "".join(chr(97 + i) for i in omitted)
        H = [i for i in range(9) if i not in omitted]
        r = np.linalg.matrix_rank(E[:, H], tol=1e-10)
        if r == 5:
            failed.append(name)
            continue
        assert r == 6
        # Actual products as two input linear forms. Test all real output
        # monomials AB, AJB by solving against the phase installation.
        slots = []
        for i in range(9):
            p = np.array([1, z[i], z[i] ** 2])
            for a, b in [(1, 1), (1 + 1j, (1 - 1j) / 2)] + (
                [(1 + 2j, (1 - 2j) / 5)] if i in H else []
            ):
                u = real(a * lam[i] * p)
                v = real(b * p)

                def linear(v):
                    return np.r_[v[:3], -v[3:]]

                slots.append(np.outer(linear(u), linear(v)).reshape(-1))
        M = np.array(slots).T
        targets = [
            np.kron(t, np.eye(9).reshape(9, 3, 3)[j]).reshape(-1)
            for t in [np.eye(2), np.array([[0, -1], [1, 0]])]
            for j in range(9)
        ]
        decoder = np.linalg.lstsq(M, np.array(targets).T, rcond=None)[0]
        assert np.max(abs(M @ decoder - np.array(targets).T)) < 1e-7
        if name in LINES:
            sizes.append(round(float(np.max(abs(decoder))), 4))
    assert set(failed) == (set(LINES) if not e else set())
    return [e, 84 - len(failed), failed, sizes]


def collision(h):
    # If t2-t1=h, their mean is f and the positive root is -2f.
    f = -(((1 - h * h / 4) / 3) ** 0.5)
    a, b, c = -2 * f, f - h / 2, f + h / 2

    def column(t, band):
        return np.array([t**i for i in band])

    out = []
    for band in [(-1, 1, 3), (0, 1, 2)]:
        X, Y, Z = [column(t, band) for t in (a, b, c)]

        def inverse(Q):
            return round(float(np.linalg.norm(np.linalg.inv(Q.T), ord=np.inf)), 5)

        out.append(
            [inverse(np.array([X, Y, Z])), inverse(np.array([X, Y, (Z - Y) / h]))]
        )
    return [h, *out]


def run(times, inputs):
    roots, certificates = enclosures()
    ts = [float((a + b) / 2) for a, b in roots]
    return {
        "roots": roots,
        "slope_intervals": certificates,
        "installs": [installation(ts, e) for e in [0, 0.001, 0.0005, 0.00025]],
        "inverse_norms": [collision(2.0 ** (-j)) for j in (3, 6, 9, 12)],
    }

"""Angular defects, genuine platform fields, signed and unsigned receiver costs."""

from fractions import Fraction as Q
from math import acos, cos, pi, sin, sqrt
from time import process_time

import numpy as np


def radii(n):
    # Compare probability calculated by angular conditioning and direct survival integration.
    z, w = np.polynomial.legendre.leggauss(n)
    t = (1 + z) / 2
    w = w / 2
    a = 1 - 0.75 * np.sin(pi * t / 2) ** 2
    # Larger a outside. Condition c<=C simultaneously.
    b = 1 - 0.75 * np.sin(pi * (t[:, None] + t[None, :] * (1 - t[:, None])) / 2) ** 2
    M = (1 - t) @ (w * ((a[:, None] - b) ** 2 / a[:, None] @ w))
    rows = {}
    for d in (1, 3):
        q = d + 1
        e = (d - 1) / q
        # Integrate in radial coordinates starting at the receiver.
        # r in [e,1] and sin² substitution at both endpoints
        r = e + (1 - e) * np.sin(pi * t / 2) ** 2
        y = r * r
        dr = (1 - e) * pi / 2 * np.sin(pi * t)
        u = q * r
        theta = np.arccos((u * u + d * d - 1) / (2 * u * d))
        gamma = np.arccos((1 + d * d - u * u) / (2 * d))
        overlap = (theta * u * u + gamma - u * d * np.sin(theta)) / pi
        p = e * e + w @ (2 * r * dr * (1 - overlap) ** 2)
        mean = (d * d + 0.5) / q**2
        change = 2 * mean - 2 * p
        rows[f"shift_{d}"] = [p, change, change - p, p / change]
        # Independent check of the lens CDF via density and mean.
        assert abs(w @ (2 * r * dr * (1 - overlap)) + e * e - mean) < 1e-12
        assert np.allclose(w @ (2 * r * dr * q * q * theta / pi), 1)
        assert abs(w @ (2 * r * dr * y * q * q * theta / pi) - mean) < 1e-11
    p = (5 / 8 - M) / 3
    rows["ellipse"] = [p, p + M, M, p / (p + M)]
    return rows


def sectors():
    rows = []
    for q in (Q(1), Q(3, 2), Q(2)):
        # Cartan/Euler primitive rho*Jx/q gives normalized ray period 1/q²
        f = 1 / q**2
        gains = [1 + 1 / q, 1 + 2 / q]
        # Chart A and reflected chart B transport normal and frame before gluing.
        for density in (1, 2):
            rows.append(
                [
                    str(q),
                    density,
                    *map(str, gains),
                    str(f * (1 + density)),
                    str(f * (1 - density)),
                ]
            )
    return rows


def geometry():
    p, q = radii(32), radii(64)
    assert all(np.max(abs(np.array(v) - q[k])) < 1e-11 for k, v in p.items())
    return {"pairs": q, "seam": sectors()}


def axial(A, H, R):
    B = Q(1) - Q(1, A) - sum(z**2 for z in H)
    r = R**2
    vals = []
    for j in (0, 2, 4):
        x, y = H[j : j + 2]
        P = x * x + y * y
        # Average trace/12 over uniform area. E|z|²=r/2 E|z|⁴=r²/3 E(z·h)²=Pr/4
        rho = r / 2
        rho2 = r * r / 3
        h2 = P * r / 4
        trace = (
            B * B
            - 2 * B * rho
            + rho2
            + 4 * h2
            - 2 * (B * (P + rho) - rho * P - rho2 - 4 * h2)
        )
        values = []
        for u, v in [(1, 0), (Q(3, 5), Q(4, 5))]:
            s, t = u * x + v * y, u * y - v * x
            signs = [(B - r - 2 * R * z) ** 2 * (R + z) for z in (s, t, -s, -t)]
            assert sum(signs) / (4 * R) == trace
            assert (signs[0] + signs[2]) / (2 * R) - r * r == (B - 4 * s * s) * (
                B - 2 * r
            )
            values.append(trace - r * r)
        assert values[0] == (B - 2 * P) * (B - 2 * r)
        vals.append(values[0])
    return vals


def receiver(A, H, R, k, cut=True, phase=0.0):
    return [normal(A, H, R, phase + 2 * pi * i / k, cut) for i in range(k)]


def normal(A, H, R, t, cut=True):
    u = H[0] * cos(t) + H[1] * sin(t)
    z = 1 - 1 / A - sum(h * h for h in H) - R * R - 2 * R * u
    return (max(z, 0) if cut else z) ** 2 * (R + u) / R


def coxeter(A, H, R):
    x, y, *_ = H
    z = complex(x, y) ** 3
    main = sum(receiver(A, H, R, 4)) / 4
    sine = sum(receiver(A, H, R, 3, phase=pi / 6)) / 3 - main
    cosine = sum(receiver(A, H, R, 3)) / 3 - main
    exact = np.fft.ifft(receiver(A, H, R, 7))
    assert abs(main - sum(receiver(A, H, R, 6)) / 6) < 1e-14
    assert abs(exact[0] - main) < 1e-14
    assert abs(complex(cosine, sine) - R * z) < 1e-14
    assert abs(2 * exact[3] - R * z) < 1e-14
    return [main, cosine, sine]


def boundary(A, H, R):
    x, y, *_ = H
    c = (1 - 1 / A - sum(z * z for z in H) - R * R) / (2 * R * sqrt(x * x + y * y))
    assert y == 0 and x > 0
    start = acos(min(1, max(-1, c)))
    # integrate just the surviving arc. Compare with full polynomial, which ignores cutoff.
    z, w = np.polynomial.legendre.leggauss(16)
    flux = (
        (1 - start / pi)
        / 2
        * sum(
            v * normal(A, H, R, start + (1 + t) * (pi - start) / 2)
            for t, v in zip(z, w, strict=True)
        )
    )
    return [flux, sum(receiver(A, H, R, 4)) / 4, sum(receiver(A, H, R, 4, False)) / 4]


def inverse(H, R, A):
    h = np.array(H, dtype=float)
    eye = np.eye(6)
    delta = 1 / 2**21

    def field(y):
        return 6 * (1 - 1 / A - y @ y) ** 2 * y

    def projected(y):
        return np.array([field(y + R * t) @ t for t in eye])

    # adversarial axis errors saturate independent call bounds, vector inverse has one error only
    obs = projected(h) + delta * np.ones(6)
    y = np.zeros(6)
    for _ in range(24):
        y += (obs - projected(y)) / 6
    v = field(h + R * eye[0]) + delta * eye[0]
    w = np.zeros(6)
    for _ in range(24):
        w += (v - field(w)) / 6
    return [np.linalg.norm(y - h) / delta, np.linalg.norm(w - (h + R * eye[0])) / delta]


def platforms():
    result = {}
    tests = [(0,) * 6, (3, -2, 4, 1, -1, 0), (1, 1, -1, 2, -3, 2)]
    for name, A in [("root", 2**256), ("end", 3 * 2**256)]:
        clean = []
        for point in tests:
            H = [Q(t, 128) for t in point]
            assert sum(h * h for h in H) < Q(1, 16) ** 2
            R, S = Q(1, 32), Q(1, 16)
            x, y = axial(A, H, R), axial(A, H, S)
            assert all(x[0] * b == y[0] * a for a, b in zip(x, y, strict=True))
            b = 2 * (x[0] * S * S - y[0] * R * R) / (x[0] - y[0])
            assert b == 1 - Q(1, A) - sum(t * t for t in H)
            clean.append(
                [
                    point,
                    [float(t) for t in x],
                    [float(t) for t in y],
                    coxeter(A, list(map(float, H)), float(S)),
                    inverse(H, float(S), A),
                ]
            )
        H = [0.5, 0, 0, 0, 0, 0]
        bad = [boundary(A, H, r) for r in (0.75, 0.875, 2)]
        result[name] = {"clean": clean, "cutoff": bad}
    return result


def run(times, inputs):
    result = {}
    for f in (geometry, platforms):
        t = process_time()
        result[f.__name__] = f()
        times[f.__name__] = process_time() - t
    return result

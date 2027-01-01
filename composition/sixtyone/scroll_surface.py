"""The section, six polar points and projected scroll, over the cyclotomic basis."""

import argparse
import json
from pathlib import Path

from .scroll_basis import G
from .scroll_field import K
from .scroll_forms import det3, determinant, generators

HERE = Path(__file__).parents[2] / "artifacts/campaign61"


def setup(sign=1):
    B = json.loads((HERE / "scroll_basis.json").read_text())
    M = [[K(*x) for x in r] for r in B["M"]]
    kap, u, v, r, s, p, q = [
        K(*B["terms"][k]) for k in ("xxx", "xaA", "xbB", "AAb", "aaB", "bbb", "BBB")
    ]
    assert u * u * v == -48 * r * s * kap and u * u * p * q * 9 == -11 * r * s * v * v
    c = -u / 2
    C2 = -q / s
    CD = sign * G * v / (3 * u)
    assert CD * CD == C2 * (-p / r)
    L = (v + u * CD) / (r * s)
    theta = -kap - L * c * c
    assert theta == kap * (11 + sign * 4 * G) and theta
    k = v / (c * r * s * C2)
    d, h = CD / (C2 * r), 1 / s
    ell = L / (c * C2)
    rho, omega = kap / (c**3 * C2), theta / (c**3 * C2)
    assert k == ell + 2 * d * h and ell + rho + omega == 0 and k == -12 * rho
    assert p == -d * d * r**3 * C2 and q == -h * h * s**3 * C2
    return {
        "M": M,
        "theta3": theta,
        "C2": C2,
        "CD": CD,
        "c": c,
        "r": r,
        "s": s,
        "d": d,
        "h": h,
        "ell": ell,
        "rho": rho,
        "omega": omega,
        "k": k,
    }


def validate(T):
    d, h, ell, rho, omega, k = [T[s] for s in ("d", "h", "ell", "rho", "omega", "k")]
    x, a, A, b, B, w = generators(6)
    M = [[b, x, a + B * h], [x, B, A + b * d], [-a + B * h, -A + b * d, x * ell]]
    F = (
        x**3 * rho
        + w**3 * omega
        + x * a * A * (-2)
        + b * A**2
        + B * a**2
        + x * b * B * k
        - b**3 * (d * d)
        - B**3 * (h * h)
    )
    assert F - (w**3 - x**3) * omega == det3(*M)
    # Singularities at x=1 have b^3=h/d, B=1/b, a^2=b(dh-ell), A=a/b.
    assert h and d and d * h != ell and ell and k**3 != 27 * ell * d * d * h * h
    assert (k - ell) == 2 * d * h
    # Substitute the literal scroll parametrization in all 3 quadrics.
    m, n, q, z = generators(4)
    t = m * n * q
    g = m * m * q
    j = n * n * q
    a0 = m * z - j * h
    a1 = n * z - g * d
    assert not (g * j - t * t)
    assert not (g * (a1 + g * d) - t * (a0 + j * h))
    assert not (t * (a1 + g * d) - j * (a0 + j * h))
    assert not (
        t**3 * (rho + omega)
        + t * a0 * a1 * (-2)
        + g * a1**2
        + j * a0**2
        + t * g * j * k
        - g**3 * (d * d)
        - j**3 * (h * h)
    )
    return {
        "b3": h / d,
        "a2_over_b": d * h - ell,
        "no_extra": k**3 - 27 * ell * d * d * h * h,
    }


def run():
    T = setup()
    d = determinant(T["M"])
    assert d
    first = [
        (-1) ** i * determinant([r[1:] for j, r in enumerate(T["M"]) if i != j]) / d
        for i in range(5)
    ]
    assert all(first)
    return {
        "determinant": d,
        "dual": first,
        "sections": [
            {
                "coefficients": {k: x for k, x in rec.items() if k != "M"},
                "nodes": validate(rec),
            }
            for rec in (T, setup(-1))
        ],
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", required=True, type=Path)
    cli.parse_args().out.write_text(
        json.dumps(run(), default=K.packet, separators=(",", ":")) + "\n"
    )

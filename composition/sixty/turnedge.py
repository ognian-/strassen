"""Exact endpoint for a four-dimensional missed subspace in the gallery."""

import argparse
import json
from pathlib import Path

from mpmath import iv

from . import turnprice as base


def parameters(real, sqrt):
    t2 = (sqrt(real(501759884800009)) - 22399977) / 20800000
    e = real(1) / 1000000
    lam = 5 * e / 2 - 2 * t2
    gamma = lam / (2 - lam / 2)
    height = 11 + gamma + gamma**2 / 4
    eta = sqrt(4 * t2 / (e - 4 * t2 / height) - 6)
    return t2, lam, gamma, height, eta


def tilted(gamma, eta, real):
    ns = base.frames(5, real, lambda _: None)
    u, h, p, q, f = ns
    for i, j, z in ((2, 4, gamma), (11, 13, -gamma)):
        h[i] -= z / 4
        h[j] += z / 4
    return [
        u,
        h,
        [a - b for a, b in zip(p, q, strict=True)],
        [z - eta * (a + b) for a, b, z in zip(p, q, f, strict=True)],
    ]


def sign(z):
    if z < 0:
        return -1
    if z > 0:
        return 1
    raise ArithmeticError("unresolved determinant sign")


def purchase(seed, ns):
    word, center, pivot, scale = seed

    def rows(d):
        return base.left(word + [d], ns)

    lo, hi = (iv.mpf(center + s) / 10**6 for s in (-1000, 1000))
    direction = sign(base.det(rows(lo)))
    assert direction * sign(base.det(rows(hi))) < 0
    for _ in range(85):
        z = (lo + hi) / 2
        if sign(base.det(rows(z))) == direction:
            lo = z
        else:
            hi = z
    d = iv.mpf([lo.a, hi.b])
    a = rows(d)
    a.pop(pivot)
    y = [(-1) ** i * base.det([b[:i] + b[i + 1 :] for b in a]) for i in range(4)]
    return [u * v * scale / 10**7 for u in word + [d] for v in y]


def run():
    old = iv.dps
    try:
        iv.dps = 70
        t2, lam, g, h, y = parameters(iv.mpf, iv.sqrt)
        e = iv.mpf(1) / 1000000
        assert t2 > 55 * e / 56 and t2 < e and lam > 0 and lam < t2
        assert g > 0 and g < iv.mpf(1) / 10**6 and y > 0 and y < iv.mpf(1) / 3
        assert (
            9 * t2 / 20
            + (g + (iv.mpf(3) / 2 - g / 4) * iv.sqrt(t2)) ** 2 / h
            + t2 / 4 * (1 + y * y / (6 + y * y))
            < e
        )
        assert (
            iv.sqrt(t2) * 10**18 > 991031210257914
            and iv.sqrt(t2) * 10**18 < 991031210257915
        )
        ns = tilted(g, y, iv.mpf)
        buys = [purchase(seed, ns) for seed in base.SEEDS[4]]
        return {
            "t_squared": "(sqrt(501759884800009)-22399977)/20800000",
            **base.gaincheck(4, ns, buys),
        }
    finally:
        iv.dps = old


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")

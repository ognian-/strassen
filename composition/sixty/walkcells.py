"""LX. Uniform finite grid for the two hidden frequencies of the walk."""

import argparse
import json
from fractions import Fraction
from pathlib import Path

from mpmath.ctx_iv import MPIntervalContext

ROOT = Path(__file__).resolve().parents[2] / "artifacts/campaign59"
SIZE = 2**16
SCALE = 10**6


def read(name):
    return json.loads((ROOT / (name + ".json")).read_text())


def outside(iv):
    """Reuse the old allocations. Pay an extra 1/2000 times the short arm."""
    q = Fraction

    def number(x):
        return iv.mpf(q(x).numerator) / q(x).denominator

    out = []
    for mode, cells, lo, hi in (
        ("low", read("alarms")["outside"][:12], q(0), q(3, 5)),
        ("high", read("hiddenfv")["high"], q(9, 10), q(1)),
    ):
        for left, right, k, r in cells:
            assert q(left) == lo
            lo = min(hi, q(right))
            k = number(k)
            r = number(r)
            j = (1 - k) / (2 - k)
            for x in (q(left), lo):
                if not x:
                    assert k == 1 and r == 1
                    continue
                if x == 1:
                    assert r == 0
                    continue
                s = number(x)

                def norm(*row, s=s):
                    return sum(t ** (1 / s) for t in row) ** s

                b = (
                    norm(1, k, k / 2, k * r)
                    + norm(1 - k, (1 - k) / 2, j, j, (1 - k) * r)
                    + norm(iv.mpf(1) / 2, 1 - j, 1 - j, 1, r)
                    + 1
                    - r
                )
                if mode == "low":
                    budget = (
                        (1 - s) * iv.ln(2) + s * iv.ln(number("74969/10000")) - s / 2000
                    )
                else:
                    budget = (
                        (1 - s) * iv.ln(number("12253/5000"))
                        + s * iv.ln(7)
                        - (1 - s) / 2000
                    )
                assert iv.ln(b) < budget
            out.append([mode, left, str(lo)])
        assert lo == hi
    return out


def chart(iv, s):
    w = 1 - s
    n = 2**s
    k = 2 / (1 + n)
    A = (1 + n) ** (1 / s)
    D = 2 ** (1 / s)
    G = A + D + 1
    t = 2 ** (-1 / w)
    r = (t * G / ((1 - t) * D)) ** s
    B = G**s * (1 - t) ** w + 1
    a = ((1 - t) * A / G) ** w / B
    b = ((1 - t) * D / G) ** w / B
    q = a * (n - 1) / 2
    v = 1 / (2 * B)
    return a, b, v, q, k, r


def works(iv, s, mode):
    a, b, v, q, k, r = chart(iv, s)
    if mode == "prism":
        return (
            a * 100 > 14
            and a * 100 < 18
            and b * 1000 > 133
            and b * 1000 < 148
            and 1000 * v > 78
            and 1000 * v < 120
            and 100 * k > 69
            and 100 * k < 80
            and 1000 * r > 5
            and 100 * r < 74
            and 1 - s < 20 * r
        )
    local = mode == "local"
    unit = iv.mpf([-1, 1]) / 10000
    bias = (21 if local else 41) * unit
    star = (35 if local else 255) * unit
    delta = iv.mpf([-1, 1]) / SIZE
    a += bias
    f = b + bias
    b += bias
    q += (1 - k) / (2 - k) * 2 * bias
    z = iv.mpf(1) / 2 + 4 * bias + star
    v += star
    x = (1 - r) * v
    n = r * v + delta
    y = x + delta
    if not (n > 0 and y > 0 and x > 0 and z > y + n and a > 0 and b > 0 and a + q > 0):
        return False
    G = iv.ln((z - y) / n)
    alpha = iv.ln(b / (a + q)) / G
    beta = iv.ln(f / n) / G
    if not abs(alpha) + abs(beta - (1 - r)) < 1:
        return False
    tau = iv.ln(1 + x / y) / G
    k1 = x / (y * (x + y)) - tau / (z - y)
    k2 = tau / n
    aa = -1 / a - 1 / b + tau * (1 / b + 1 / (a + q)) + (k1 + k2) * alpha**2
    av = k1 * alpha * beta + k2 * alpha * (beta - 1)
    vv = -1 / v - (1 - tau) / f + k1 * beta**2 + k2 * (1 - beta) ** 2
    if local:
        return aa < 0 and aa * vv > av**2
    return aa + abs(av) < 100 and vv + abs(av) < 100


def mesh(iv, mode, left=600000, right=900000):
    if works(iv, iv.mpf([left, right]) / SCALE, mode):
        return [right]
    assert right - left >= 2, (mode, left, right)
    center = (left + right) // 2
    return mesh(iv, mode, left, center) + mesh(iv, mode, center, right)


def run():
    iv = MPIntervalContext()
    iv.dps = 25
    d = iv.mpf(1) / SIZE
    assert 2 * d * (1 - iv.ln(2 * d) + iv.ln(5)) < iv.mpf(1) / 2500
    return {
        "bits": 32,
        "grid": SIZE,
        "suffix": outside(iv),
        "interior_scale": SCALE,
        "right_ends": {name: mesh(iv, name) for name in ("prism", "medium", "local")},
    }


def save(result):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    opt = parser.parse_args()
    opt.out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    save(run())

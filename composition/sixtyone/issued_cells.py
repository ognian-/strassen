"""A larger cell, including the second control in the actual conditional Hessian."""

import argparse
import json
from fractions import Fraction
from pathlib import Path

from mpmath.ctx_iv import MPIntervalContext

from composition.sixty.walkcells import chart, read

N = 32766
S = 10**6


def exterior(iv):
    f = Fraction

    def val(x):
        return iv.mpf(f(x).numerator) / f(x).denominator

    bounds = []
    for label, lo, hi, rows in [
        ("low", f(0), f(3, 5), read("alarms")["outside"][:12]),
        ("high", f(9, 10), f(1), read("hiddenfv")["high"]),
    ]:
        for start, end, k0, r0 in rows:
            assert f(start) == lo
            k = val(k0)
            r = val(r0)
            j = (1 - k) / (2 - k)
            b = min(hi, f(end))
            for a, c in (
                zip([lo, f(1, 2)], [f(1, 2), b], strict=True)
                if lo < f(1, 2) < b
                else [(lo, b)]
            ):
                coef = 2000 if label == "low" and a >= f(1, 2) else 1250
                for t in (a, c):
                    if t == 0:
                        assert k == 1 and r == 1
                        continue
                    if t == 1:
                        assert r == 0
                        continue
                    s = val(t)

                    def norm(*row, s=s):
                        return sum(w ** (1 / s) for w in row) ** s

                    M = (
                        norm(1, k, k / 2, k * r)
                        + norm(1 - k, (1 - k) / 2, j, j, (1 - k) * r)
                        + norm(val("1/2"), 1 - j, 1 - j, 1, r)
                        + 1
                        - r
                    )
                    if label == "low":
                        bill = (
                            (1 - s) * iv.ln(2)
                            + s * iv.ln(val("74969/10000"))
                            - s / coef
                        )
                    else:
                        bill = (
                            (1 - s) * iv.ln(val("12253/5000"))
                            + s * iv.ln(7)
                            - (1 - s) / coef
                        )
                    assert iv.ln(M) < bill
                bounds.append([label, str(a), str(c), coef])
            lo = b
        assert lo == hi
    return bounds


def shape(iv, local, l, r):
    a, b, u, q, k, r0 = chart(iv, iv.mpf([l, r]) / S)
    move = iv.mpf([-1, 1]) / N
    rad = iv.mpf([-1, 1]) / 10000
    ordinary = rad * (21 if local else 60)
    hidden = rad * (35 if local else 330)
    a += ordinary
    f = b + ordinary
    b += ordinary
    q += 2 * ordinary * (1 - k) / (2 - k)
    z = iv.mpf(1) / 2 + 4 * ordinary + hidden
    u += hidden
    v = u
    x = (1 - r0) * u
    y = (1 - r0) * v + move
    n = r0 * v + move
    if not (a > 0 and b > 0 and a + q > 0 and y > 0 and x > 0 and n > 0 and z - y > n):
        return False
    G = iv.ln((z - y) / n)
    alpha = iv.ln(b / (a + q)) / G
    beta = iv.ln(f / n) / G
    tau = iv.ln(1 + x / y) / G
    if not abs(alpha) + abs(beta - (1 - r0)) < 1:
        return False
    k1 = x / (y * (x + y)) - tau / (z - y)
    k2 = tau / n
    aa = -1 / a - 1 / b + tau * (1 / b + 1 / (a + q)) + (k1 + k2) * alpha**2
    av = k1 * alpha * beta + k2 * alpha * (beta - 1)
    vv = -1 / v - (1 - tau) / f + k1 * beta**2 + k2 * (1 - beta) ** 2
    if local:
        return aa < 0 and aa * vv > av**2
    return aa + abs(av) < 250 and vv + abs(av) < 250


def mesh(iv, local, l=600000, r=900000):
    if shape(iv, local, l, r):
        return [r]
    assert r > l + 1, (l, r, local)
    m = (l + r) // 2
    return mesh(iv, local, l, m) + mesh(iv, local, m, r)


def run():
    iv = MPIntervalContext()
    iv.dps = 27
    d = iv.mpf(1) / N
    assert 2 * d * (1 - iv.ln(2 * d) + iv.ln(5)) < 1 / iv.mpf(1250)
    assert 250 * d * d / 4 < iv.mpf(".6e-7")
    assert iv.mpf(".032") ** 2 / (2 * iv.mpf(".152")) > 104 * d
    assert iv.mpf(".74") * iv.ln(1 / (iv.mpf(".74") * iv.mpf(".036"))) < iv.mpf("2.7")
    assert iv.mpf(".1") * (1 + iv.ln(10 / d)) < iv.mpf("1.4")
    assert iv.ln(iv.mpf(".194") / iv.mpf(".119")) + iv.mpf(".31") * iv.ln(
        1 / iv.mpf(".023")
    ) + iv.ln(2) < iv.mpf("2.4")
    return {
        "size": N,
        "letters": [(N // 2) * (N // 2 + 1), N],
        "exterior": exterior(iv),
        "medium": mesh(iv, False),
        "local": mesh(iv, True),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")

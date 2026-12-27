"""Analytic scalar comparison. The critical norm is a convergent correction to a cosine series."""

from functools import cache

import mpmath as mp


def critical(s, t, K):
    # For 0<s<=t<=1. Split off 1/(pi k). The remaining series after
    # K has absolute error below 1/(2 pi^3 K^2), before rounding.
    pi = mp.pi

    def f(x):
        return mp.re(mp.polylog(3, mp.expj(pi * x))) if x else mp.zeta(3)

    v = (f(t - s) - f(t + s)) / (pi**3 * s * t)
    return (
        1
        + v
        + 2
        * mp.fsum(
            (1 / mp.sqrt(1 + (pi * k) ** 2) - 1 / (pi * k))
            * mp.sinc(pi * k * s)
            * mp.sinc(pi * k * t)
            for k in range(1, K + 1)
        )
    )


def first(s, t):
    # Exact Neumann inverse of 1 - d^2/dx^2.
    if not t:
        return mp.coth(1)
    return (1 - (mp.sinh(s) / s if s else 1) * mp.sinh(1 - t) / mp.sinh(1)) / t


def squared(a, b, c):
    return 1 - b * b / (a * c)


def cert_order(t, diag, tail):
    # First achieve at least half the squared norm. The higher
    # frequencies beyond the first lobe obey the stated envelope.
    u = 1
    k = 0
    before = 0
    while u < (diag + tail) / 2:
        k += 1
        e = 2 * mp.sinc(mp.pi * k * t) ** 2 / mp.sqrt(1 + (mp.pi * k) ** 2)
        assert k * t <= mp.mpf(".5") and e > 2 * t / mp.pi**3
        before = u
        u += e
    assert before < (diag - tail) / 2 and u > (diag + tail) / 2
    return k + 1


def show(v):
    return mp.nstr(v, 11)


def run(times, inputs):
    # The continued cosine series can involve differences of order 2^-512.
    with mp.workdps(206):
        K = 320
        tail = 1 / (2 * mp.pi**3 * K**2)

        @cache
        def C(s, t):
            return critical(s, t, K)

        rows = []
        for m in (2, 4, 8, 12, 16, 20, 32, 64, 128):
            t = mp.mpf(2) ** (-m)
            d = C(t, t)
            h = t / 2
            s = t * t
            dy = squared(C(h, h), C(h, t), d)
            long = squared(C(s, s), C(s, t), d)
            regular = squared(first(0, 0), first(0, t), first(t, t))
            rows.append(
                {
                    "depth": m,
                    "critical_norm2": show(d),
                    "half_squared": show(dy),
                    "half_scaled": show(dy * mp.log(1 / t)),
                    "square_squared": show(long),
                    "strong_scaled": show(regular / t),
                    "reads_half": cert_order(t, d, tail) if m <= 20 else None,
                }
            )
        return {
            "K": K,
            "series_tail": show(tail),
            "critical_limit": show(9 * mp.log(3) / 4 - 3 * mp.log(2)),
            "strong_limit": show(mp.tanh(1) / 3),
            "rows": rows,
        }

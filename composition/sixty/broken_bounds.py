"""Outward rational bounds in the common omitted-direction exclusion."""

from fractions import Fraction as Q
from math import isqrt


def root_upper(a):
    s = 10**11
    return Q(isqrt((a * s * s) // 1) + 1, s)


def verify():
    t = Q(31, 10000)
    c2 = Q(3, 4)
    c = root_upper(c2)
    lo = c - Q(1, 10**11)
    assert lo**2 < c2 < c**2
    rho = Q("1.32287565")
    assert rho**2 < Q(7, 4)
    d = 1 - lo
    k = 7 + 4 * d * d
    h = Q(28, 3)
    assert h + 16 * t / 3 + 7 * t * t < Q("9.35")
    assert 32 * c * t / 3 < 2 * h * lo
    diagonal = Q("9.35") + Q(7, 15)
    off = (7 + 4 * (1 - c) ** 2 - 16 * c * t * d / (1 - d * t)) / c2
    assert off > Q("9.421") and 16 * c * t / (1 - d * t) < 2 * off * lo
    slack = Q(".052")
    assert 2 * diagonal + 2 * k / c2 + 2 * k * t * t - Q("38.44") < slack
    av = Q(".029")
    uv = Q(".00554")
    aoff = Q(".02213")
    assert slack / min(Q(80, 9) * Q(".45") ** 2, Q("9.4") / 4) < av
    assert slack / min(Q(80, 9) * Q("1.05") ** 2, Q("9.4")) < uv
    assert 4 * slack / Q("9.4") < aoff
    gvo = Q("2.2")
    assert (
        7 * (root_upper(aoff) / (2 * (1 - c)) + (1 + c) * t * root_upper(uv)) ** 2 < gvo
    )
    gmin = Q("9.19")
    gmax = Q("9.348")
    assert h + 14 * t / 3 + 7 * c2 * t * t < gmax
    ad = Q(".565")
    ao = Q(".097")
    assert Q(4, 9) * (Q("1.05") + root_upper(slack * Q(9, 80))) ** 2 < ad
    assert (2 * d * (1 / lo + t)) ** 2 < ao
    corr = Q(".0063")
    assert c * t / rho * root_upper(gmax) + t * t / 4 < corr
    assert min(diagonal - ad, off - ao) - slack - corr > gmin
    assert c * t / rho * root_upper(4 * gmax * uv) + t * t * uv / 4 < Q(".001")
    lower = Q("19.19")
    upper = Q("19.221")
    side = Q(".21")
    vmax = 4 * gmax - lower
    vmin = 4 * gmin - upper
    assert (
        root_upper(av * 2 * (ad + ao))
        + c * t / (2 * rho) * (root_upper(4 * upper) + root_upper(vmax * uv))
        + t * t / 4 * root_upper(4 * uv)
        < side
    )
    assert vmin - side >= Q("17.3")
    assert 2 * gvo + 2 * gmax - lower < Q("3.91")
    r = Q(".0014")
    assert 2 * Q(".08") ** 2 / (Q("17.3") - 2 * Q("3.91")) < r
    assert lower - vmax - 2 * r > Q(".98")
    assert upper - vmin + 2 * r < Q("1.69")
    assert side + r < Q(".212")
    a, b = Q("16.98"), Q("1.71")
    assert lower - gvo - r > a
    assert 2 * gmax - lower + gvo < b
    left = Q(".98") * (a - b) - 4 * Q(".212") * root_upper(2 * gmax * b)
    right = 2 * gmax * 2 * (gmax - gmin) + (Q("1.69") ** 2 + 4 * Q(".212") ** 2) / 2
    assert left > 10 and right < 8
    return {"latest": 12, "left_above": 10, "right_below": 8}

"""Split each possible warning and test the actual second prefixes."""

import json
from fractions import Fraction

from mpmath.ctx_iv import MPIntervalContext

REQUIRES = ("calendar", "alarms")


def panels(iv, theta):
    w = 1 - theta
    j = 2**theta
    a = (1 + j) ** (1 / theta)
    b = 2 ** (1 / theta)
    g = a + b + 1
    t = 2 ** (-1 / w)
    assert 0 < t < b / (b + g)
    normal = g**theta * (1 - t) ** w + 1
    r = (t * g / ((1 - t) * b)) ** theta
    A = ((1 - t) * a / g) ** w / normal
    B = ((1 - t) * b / g) ** w / normal
    V = 1 / (2 * normal)
    x = V * (1 - r)
    # Total d,e on the first side, and mass of e on the other side.
    y = A * (j - 1) / 2
    z = A * (j + 1) / 4
    half = iv.mpf(1) / 2
    assert 0 < x < V < half and 0 < z < half

    def h(p, q):
        return (p * iv.ln(1 + q / p) + q * iv.ln(1 + p / q)) / iv.ln(2)

    # Use the tight second information on the same initial law as reference.
    alpha = h(A + B, y) - h(A, y)
    beta = h(half - x, 2 * x) - h(x, V - x)
    return {
        "none": alpha + h(half, x) - beta,
        "de": alpha + h(half - z, x) - beta,
        "fv": alpha + h(half - V, x) - beta,
        "ab": h(half, x) - beta,
    }


def run(times, inputs):
    menu = json.loads((inputs / "calendar.json").read_text())["menus"]["3"]
    prior = json.loads((inputs / "alarms.json").read_text())
    assert prior["classes"] == ["ab", "c", "de", "fv", "u"]
    starts = [set(), set()]
    exceptions = []
    for (first, second), letters, _ in menu["menus"]:
        side = int(first not in (4, 12))
        starts[side].add(first)
        if side == 0:
            assert "a" not in letters or not set("de").intersection(letters)
        elif "u" in letters:
            assert not set("cdf").intersection(letters)
            if "e" in letters:
                exceptions.append([first, second])
    assert exceptions
    left, right = map(Fraction, prior["inside"])
    iv = MPIntervalContext()
    iv.dps = 25
    denominator = 16384
    assert (left * denominator).denominator == (right * denominator).denominator == 1
    limits = {"none": (10, 30), "de": (1, 25), "fv": (1, 25), "ab": (-25, -5)}
    for i in range(int(left * denominator), int(right * denominator)):
        box = iv.mpf([i, i + 1]) / denominator
        for key, value in panels(iv, box).items():
            lo, hi = limits[key]
            assert lo < 1000 * value < hi, (i, key, value)
    return {
        "starts": [sorted(s) for s in starts],
        "eu_exceptions": exceptions,
        "slopes": [left, right],
        "pieces": (right - left).numerator
        * (denominator // (right - left).denominator),
        "bounds_in_thousandths": limits,
        "surviving_split": ["a", "b", "c", "de", "fv", "u"],
    }

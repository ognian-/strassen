"""LXI. Pilot incidence, orientation and loss in the installed direct and shifted bins."""

import json
from fractions import Fraction as Q
from itertools import combinations
from math import ceil, comb
from pathlib import Path

from ..fiftynine.rayscan import CELLS, interval, score, vector
from .aperture import output

ROOT = Path(__file__).resolve().parents[2] / "artifacts"


def single(i, t):
    b = min(t, Q(1, i))
    return b - i * b * b / 2


def decode(x, y):
    lo, hi = sorted([x, y])
    r = lo / hi
    if r < Q(1, 40):
        return hi, hi - 64 * lo
    if r < Q(15, 128):
        return hi + 64 * lo, hi
    return hi, lo


def green():
    raw = json.loads((ROOT / "campaign59/rayscan.json").read_text())["plans"]["one_bit"]
    rows = []
    records = []
    for slope, cut in raw["settings"]:
        k, t = Q(slope), Q(cut)
        for u, w in [(Q(0), t), (t, Q(1))]:

            def f(i, j, u=u, w=w, k=k):
                return interval(i, j, k, w) - interval(i, j, k, u)

            x = sum(f(i, j) for i, j in CELLS) / 25
            v = sum(single(i, w) - single(i, u) for i in range(1, 6)) / 5
            z = x + (f(1, 1) - f(1, 2) - f(2, 1) + f(2, 2)) / 400
            assert 0 < z <= v and 0 < x <= v
            for g, rho in [(Q(1, 2), Q(1, 8)), (Q(3, 4), Q(2, 9)), (Q(1), Q(1, 3))]:
                pred = g * (x + rho * (z - x))
                pilots = (g * v, g * rho * v, g * (1 - rho) * v / 64)
                for a, b in combinations(pilots, 2):
                    ga, gb = decode(a, b)
                    assert (ga, gb) == (g * v, g * rho * v)
                    assert x + (pred * v - ga * x) / gb == z
            rows.append(vector(f))
            records.append([k, u, w, v, x, z])
    multiplier = Q(score(rows, [1] * 16)[1])
    assert multiplier == Q(raw["direct"])
    floor = min(x[3] for x in records)
    # ε ≤ vmin·10^(-6) implies denominator at least 1/17 even after decoding.
    eps = min(floor / 10**6, 1 / (100 * 131 * 17 * multiplier))
    return {
        "direct": multiplier,
        "bins": records,
        "min_reference": floor,
        "max_abs_error": eps,
        "bits": next(i for i in range(100) if Q(1, 2**i) < eps),
        "trials_per_channel": ceil(Q(4, 1) / eps**2),
    }


def ratios(rows):
    eta = Q(1, 10**5)
    low, high = 1 - eta, 1 + eta
    g = high / low

    def r(item):
        a, b = (Q(str(x)) for x in item["bands"])
        return a / b

    data = sorted(rows, key=r)
    terms = []
    for left, right in combinations(data, 2):
        d = r(right) / r(left)
        if d > g * g:
            continue
        x = d / g
        assert x > 1
        # Gain pairs of higher and lower ratio histories in that order.
        same = ((low, low * x), (high, low))
        cross = ((low, high), (high, high / x))
        for (u, v), (z, w) in [same, cross]:
            assert low <= min(u, v, z, w) <= max(u, v, z, w) <= high
            assert d * u * w == v * z
        weight = 1 / (x - 1 + g / x)
        assert 0 < weight < 1
        margin = weight * low * (x - 1)
        assert low - weight * high / x == margin
        terms.append(
            {
                "names": [right["name"], left["name"]],
                "D": d,
                "tag": weight,
                "epsilon_per_unit": margin / 2,
                "same": same,
                "cross": cross,
            }
        )
    if not terms:
        return None
    critical = min(terms, key=lambda t: t["D"])
    return {
        "controls": terms,
        "critical": critical["names"],
        "tag_ppm": round(float((1 - critical["tag"]) * 10**6), 8),
        "allow_ppm": round(float(critical["epsilon_per_unit"] * 10**6), 8),
    }


def overlap(p, q, n):
    # Equal prior Bayes risk in a fresh Bernoulli history.
    return (
        sum(
            comb(n, j) * min(p**j * (1 - p) ** (n - j), q**j * (1 - q) ** (n - j))
            for j in range(n + 1)
        )
        / 2
    )


def flags():
    rows = []
    for d in (16, 12):
        t = Q(d - 1, d)
        p0, pl, ph = t**52, t**27, t**702
        assert p0**27 == ph * pl**26 == t**1404

        def price(target, p0=p0):
            p, q = float(p0), float(target)
            a, b = 0, 1
            while overlap(p, q, b) > 0.1:
                b *= 2
            while b > a + 1:
                k = (a + b) // 2
                if overlap(p, q, k) > 0.1:
                    a = k
                else:
                    b = k
            return [b, round(overlap(p, q, a), 9), round(overlap(p, q, b), 9)]

        rows.append(
            {
                "root": t,
                "activation": float(t**1404),
                "light": price(pl),
                "heavy": price(ph),
                "random_group": price((ph + 26 * pl) / 27),
            }
        )
    return rows


def run():
    data = json.loads((ROOT / "campaign60/driftinverse.json").read_text())["laws"]
    return {
        "green": green(),
        "bands": [
            [k, h, ratios([x for x in data if x["order"] == k and x["h"] == h])]
            for k in (64, 96)
            for h in (256, 4096, 65536)
        ],
        "flags": flags(),
    }


if __name__ == "__main__":
    output(run)

"""Coarse stopping versus final accuracy on a genuinely changing hidden band."""

from decimal import Decimal as D
from decimal import localcontext

from ._write import emit
from .renewal_clients import read


def population(logh, logscale):
    h = D(2) ** (-logh)
    scale = D(2) ** (-logscale)
    E = h
    mass = h ** D("2.5")

    # F(t)=2t^(5/2)-t^(7/2) up to one.
    def H(y, b):
        return y**b * (
            1
            + b
            * sum(
                c * (1 - y ** (a - b)) / (a - b)
                for c, a in [(2, D("2.5")), (-1, D("3.5"))]
            )
        )

    def measures(y):
        t = H(y, 3)
        low = H(y / 2, 3)
        u = H(y, 6)
        unequal = low + (u - t) / 8
        return t, low, u - t * t, unequal - low * t

    t, low, q, z = measures(2 * h)
    path = [(D(0), scale), (D(1) / 2, scale), (D(3) / 4, scale * 2), (D(1), scale / 2)]

    def test(active):
        return sum(g * rho * q for g, rho in active) / len(active)

    def ratio(arms):
        a, b, c = arms
        R = sum(g * t for g, rho in a) / len(a)
        T = sum(g * t * t for g, rho in a) / len(a)
        J = sum(g * (t * t + rho * q) for g, rho in a) / len(a)
        U = sum(g * (low * t + rho * z) for g, rho in b) / len(b)
        low1 = sum(g * low for g, rho in c)
        low2 = sum(g * low * low for g, rho in c)
        return (U - R * low2 / low1) / (J - T)

    fine = ratio((path, path, list(reversed(path[:3]))))
    moved = ratio((path, [(g, rho * 2) for g, rho in path], path))
    assert abs(fine - z / q) < D("1e-28") and abs(moved / fine - 2) < D("1e-28")
    threshold = D(1) / (mass * E) ** 2
    oracle = (scale * mass + mass**2) / (scale * mass * E) ** 2
    m = D(4)
    while m < threshold and m * test(path) < E**-2 + m.sqrt() * mass / E:
        m *= 4
    reference = read("campaign61/renewal_band")["limits_and_slopes"][2]
    base, slope = D(str(reference[1])), D(str(reference[3]))
    c = (fine - base) / (2 * h * slope)
    return [
        logh,
        logscale,
        "fresh" if m >= threshold else "mixed",
        float(min(m, threshold) / min(oracle, threshold)),
        float(fine),
        float(moved),
        float(c),
    ]


def run():
    with localcontext() as ctx:
        ctx.prec = 70
        return [population(i, j) for i in [8, 12, 16] for j in [3, 20, 45, 80]]


if __name__ == "__main__":
    emit(run)

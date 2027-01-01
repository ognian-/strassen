"""One common first physical channel, with four late conditional instructions."""

from ..sixtyone.issued_family import LN2, PRICE, SAFETY, Q, U, h, ln
from ._write import emit

r = 7800000
d = 39 * r // 10
x = U + r - d
m = U - r
p = 2 * U // 5
z = 4 * U - r - p
limit = 7 * U * ln(PRICE)
P0 = h(7 * U - z - x, z + x) - h(p, U - p) - h(x, d)


def bills(w, k):
    v = w * 1000
    y = w * k
    return (
        P0 + h(z - y, x + y) - h(y, v - y) - limit,
        h(m, U + r) + h(v, m - v) - h(x, y) - 2 * U * LN2,
    )


def slopes(w, k):
    v = w * 1000
    y = w * k
    return (
        k * (ln(z - y) - ln(x + y)) - h(k * 10**6, U - k * 10**6) // 10**6,
        1000 * (ln(m - v) - ln(v)) - k * (ln(x + y) - ln(y)),
    )


def run():
    # Bound one cost by its upper tangent and the other by its own upper tangent.
    bounds = [0, 158500, 232000, 316500, 992200]
    choices = [1000, 928, 870, 793]
    out = []
    for i, k in enumerate(choices):
        l, t = bounds[i : i + 2]
        w = t if i != 3 else 749000
        a = bills(w, k)[0] + max((j - w) * slopes(w, k)[0] for j in (l, t))
        if i:
            b = bills(l, k)[1] + max(0, (t - l) * slopes(l, k)[1])
        else:
            b = Q * ((m - x) ** 2 // (4 * x) + 1 - r * r // U)
        out.append([l, t, k, (-a - SAFETY) // Q, (-b - SAFETY) // Q])
    # At successive pairs, rule out k below the cut on the first and above on the second.
    grid = [8000, 162000, 240000, 400000]
    cuts = [999, 923, 861]
    lows = []
    for i, k in enumerate(cuts):
        v = grid[i + 1] * 1000
        assert k * (x + z - v) > 1000 * x
        b = bills(grid[i], k)[1]
        a = bills(grid[i + 1], k)[0] - 7 * U * (ln(2450700000) - ln(PRICE))
        lows.append([grid[i], grid[i + 1], k, (b - SAFETY) // Q, (a - SAFETY) // Q])
    assert min(min(row[-2:]) for row in out + lows) > 0, (out, lows)
    return {"p": p, "r": r, "d": d, "mass_unit": U, "upper": out, "lower": lows}


if __name__ == "__main__":
    emit(run)

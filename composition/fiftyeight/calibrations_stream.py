"""Successive chronological return codes under a sticky unequal prior."""

from functools import cache

from ..fortyseven.common import past

SCALE = 10**30


def series(u, v, k, m, up):
    """Directed interval bound of sum y^j and sum (m-j)y^j, y=(u/v)^(2^k)."""

    def divide(a, b=SCALE):
        return (a + up * (b - 1)) // b

    y = divide(SCALE * u, v)
    for _ in range(k):
        y = divide(y * y)
    # Concatenate two copies of the prefix and possibly append one term.
    p, s, t, r = SCALE, 0, 0, 0
    for bit in bin(m)[2:]:
        t, s, p, r = t + r * s + divide(p * t), s + divide(p * s), divide(p * p), r * 2
        if bit == "1":
            p = divide(p * y)
            t, s, r = t + s, s + p, r + 1
    assert r == m
    return s, t


@cache
def charge(u, v, e, k, up):
    N = u + v
    D = N * N * (1 << e)
    d = 1 << k
    M, r = divmod(N - 1, d)
    fixed = N.bit_length() + k + 1 + 1 + 2
    cost = SCALE * (fixed * D + (k + 1) * (D + 2 * (N - 1) * u * v))
    for a, b in [(u, v), (v, u)]:
        s, t = series((N << e) - b, N << e, k, M, up)
        cost += (a * (N << e) + r * u * v) * s + d * u * v * t
    return (cost + up * (D - 1)) // D


def price(p, e):
    controls = p["minimum"]
    rows = [(menu[3][i], j) for j, menu in enumerate(p["controls"]) for i in range(5)]
    out = []
    for (a, i, x, y, u, v), j in rows:
        if a >= controls:
            continue
        for k in range((u + v).bit_length() + 1):
            # A larger k cannot help after every possible length fits.
            l, h = [a * SCALE + charge(u, v, e, k, b) for b in (0, 1)]
            assert 0 <= h - l < SCALE // 10**8
            out.append((l, h, k, i, j, x, y))
    l = min(row[0] for row in out)
    h, k, i, j, x, y = min(row[1:] for row in out)
    assert h < controls * SCALE or l >= controls * SCALE
    return [
        e,
        l // 10**22,
        (h + 10**22 - 1) // 10**22,
        k,
        i,
        j,
        x,
        y,
        h < controls * SCALE,
    ]


def run(times, inputs):
    hist = past(57, "calibrations_packets")
    ans = []
    for p in hist["panels"]:
        rows = [price(p, e) for e in range(15)]
        ans.append(
            {
                "baseline": p["minimum"],
                "receiver": p["receiver"],
                "literal": p["literal"],
                "grid": rows,
                "first": next((u[0] for u in rows if u[-1]), None),
            }
        )
    charge.cache_clear()
    return ans

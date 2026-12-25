"""Continue whole-square tests and change the order of integer jet agreement."""

from collections import Counter
from fractions import Fraction as Q
from math import isqrt

from ..fiftythree._balls import (
    HALF,
    ONE,
    PI,
    QTR,
    UP,
    Disk,
    U,
    ceil,
    g,
    trig,
)
from ..fiftythree.disks import WIDTH, WINDOWS, certify, point
from .common import old


def polypower(s, m):
    a = ONE
    while m:
        if m % 2:
            a = a * s
        m //= 2
        if m:
            s = s * s
    return a


def center(x, y, m, target):
    z = Disk(x, y)
    s, c = trig(x, y)
    a = z.half() + QTR
    f = z + QTR - a * c
    d = ONE - c.half() + a * PI * s
    b = Disk((target - 1) * U) - PI.half()
    h = b * (z - HALF) - QTR
    w = polypower(s, m - 1)
    return (f + w * s * h, d + Disk(m * U) * PI * w * c * h + b * w * s)


def advance(z, m, target):
    f, d = center(z.x, z.y, m, target)
    with UP:
        e = int(g.ceil(g.exp(g.const_pi() * (abs(z.y) + z.r) / U) * U))
    a = z.mag + z.r
    power = U
    for _ in range(m):
        power = ceil(power * e)
    scale = 10 * m * m * (2 * U + 3 * a) + 24 * m * U
    second = ceil((7 * U + 5 * a) * e + scale * power)
    r = f.r + ceil((d.mag + d.r) * z.r) + ceil(second * z.r * z.r, 2 * U * U)
    return Disk(f.x, f.y, r)


def traps():
    # Supremum of the product bound on the integer and half disks.
    out = []
    for m in (4, 8, 16):
        for rho, integer in ((Q(1, 1000), True), (Q(1, 4096), False)):
            e = 1 / (1 - 4 * rho)
            w = 4 * rho * e if integer else e
            h = (2 + 3 * (2 + rho)) if integer else Q(1, 4) + 3 * rho
            t = (
                18 * e
                + 10 * m * m * e * e * w ** (m - 2) * h
                + 24 * m * e * w ** (m - 1)
            )
            assert t < (160 if integer else 1400)
            out.append([m, integer, t.__ceil__()])
    return out


def cert(x, y, r, m, target):
    z = Disk((x * U).__floor__(), (y * U).__floor__(), 2 + (99 * r * U / 70).__ceil__())
    for i in range(161):
        if z.mag - 1 - z.r > 16 * U:
            return "X"
        if z.mag + z.r > 16 * U:
            return "u"
        for label, c, d in (
            ("z", 0, 1000),
            ("c", U, 4000),
            ("c", 2 * U, 2500),
            ("h", U // 2, 4096),
        ):
            if label == "h" and target:
                continue
            if (isqrt((z.x - c) ** 2 + z.y**2) + 1 + z.r) * d < U:
                return label
        if i < 160:
            z = advance(z, m, target)
    return "u"


def resume(row):
    window, name, _, _, _, out, _ = row
    r = WINDOWS[window][1] / WIDTH
    total = Counter()
    nextrows = []
    for i, j, _, history, _ in out:
        x, y = point(window, WIDTH, i, j)
        ids = history[-1][2]
        assert len(ids) == 64
        nextlabels = []
        for a in range(16):
            for b in range(16):
                value = ids[(a // 2) * 8 + b // 2]
                if value == "u":
                    t, _ = certify(
                        x - r + r * (2 * a + 1) / 16,
                        y - r + r * (2 * b + 1) / 16,
                        r / 16,
                        name,
                    )
                    value = "X" if t == "cutoff" else t[0]
                nextlabels.append(value)
        total.update(nextlabels)
        nextrows.append([i, j, "".join(nextlabels)])
    return [window, name, dict(total), nextrows]


def run(times, inputs):
    z = old("disks")["records"]
    limit = traps()
    centers = []
    for window in WINDOWS:
        spots = sorted(
            {
                (i, j)
                for w, name, _, _, _, out, _ in z
                if w == window and name in ("G0", "G2")
                for i, j, *_ in out
            }
        )
        r = WINDOWS[window][1] / WIDTH
        rows = []
        for m in (4, 8, 16):
            for target in (0, 2):
                for i in range(-10, 11):
                    a, d = center(i * U, 0, m, target)
                    assert (
                        abs(a.x - U * ((3 * i + 1 if i % 2 else i) // 2))
                        <= a.r
                        < U // 10**30
                    )
                    assert abs(d.x - U * (1 + 2 * (i % 2)) // 2) <= d.r < U // 10**30
                a, d = center(U // 2, 0, m, target)
                assert (
                    abs(a.x - U // 2) <= a.r < 10**5
                    and abs(d.x - target * U) <= d.r < 10**5
                )
                table = []
                totals = [Counter() for _ in range(3)]
                for i, j in spots:
                    x, y = point(window, WIDTH, i, j)
                    codes = []
                    for depth, counts in zip((0, 8, 24), totals, strict=True):
                        k = cert(x, y, r / 2**depth, m, target)
                        if codes and codes[-1] != "u":
                            assert k in ("u", codes[-1])
                            k = codes[-1]
                        counts[k] += 1
                        codes.append(k)
                    table.append("".join(codes))
                rows.append([m, target, totals, table])
        centers.append([window, spots, rows])
    return {"bounds": limit, "subdivide": [resume(row) for row in z], "growth": centers}

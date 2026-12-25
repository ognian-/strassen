"""Dimensions of the same words on explicit entire maps with fixed seventh jets."""

from functools import cache
from itertools import pairwise, product

from ..fiftythree._balls import ONE, PI, QTR, Disk, trig
from ..fiftythree.strips import MEM, M, R, U, ceil, pressure


@cache
def center(i, sign):
    z = Disk(i * (U // R))
    s, c = trig(z.x, 0)
    a = z.half() + QTR
    f = z + QTR - a * c
    d = ONE - c.half() + a * PI * s
    r = s * s
    p = Disk(sign * U).half() * r * r * r * s
    return f + p * s * c, d + p * PI * (Disk(8 * U) * c * c - r)


def enclosure(lo, hi, sign):
    mid = (lo + hi) // 2
    _, d = center(mid, sign)
    error = d.r + 441 * (hi - mid) * (U // R)
    t = d.x if hi < 5 * R else -d.x
    return (t - error) * M // U, ceil((t + error) * M)


def strip(b, sign):
    left = R * (17 + 4 * b) // 4
    h = R // 4096
    bands = [enclosure(i, i + h, sign) for i in range(left, left + R // 2, h)]
    lo = min(x for x, _ in bands)
    hi = max(x for _, x in bands)
    assert 3 * M < lo <= hi < 16 * M
    return lo, hi


def root(t, b, sign):
    def lower(i):
        z, _ = center(i, sign)
        d = z.x - t * (U // R)
        assert abs(d) > z.r
        return (d < 0) ^ b

    lo, hi = (17 + 4 * b) * R // 4, (19 + 4 * b) * R // 4
    assert lower(lo) and not lower(hi)
    while hi - lo > 1:
        m = (lo + hi) // 2
        if lower(m):
            lo = m
        else:
            hi = m
    return lo, hi


def one(sign):
    bounds = [strip(b, sign) for b in (0, 1)]
    H = {"": (4 * R, 6 * R)}
    boxes = []
    for n in range(1, MEM + 2):
        layer = []
        for w in product("01", repeat=n):
            w = "".join(w)
            b = int(w[0])
            s, t = H[w[1:]]
            if b:
                s, t = t, s
            a = root(s, b, sign)[0]
            c = root(t, b, sign)[1]
            H[w] = (a, c)
            j, k = H[w[:-1]]
            assert j < a < c < k
            layer.append([w, a, c, *enclosure(a, c, sign)])
        boxes.append(layer)
    center.cache_clear()
    bound = []
    for limit in (70, 94):
        x = pressure(layer, limit, True, 0.28)
        a = pressure(layer, limit, True, x["bound"] / M)
        b = pressure(layer, limit, False, x["bound"] / M)
        assert a["bound"] < b["bound"]
        bound.append([limit, a, b])
    return {"sign": sign, "strips": bounds, "boxes": boxes, "dimensions": bound}


def run(times, inputs):
    result = [one(i) for i in (-1, 0, 1)]
    for j in (0, 1):
        ordered = sorted(
            (r["dimensions"][j][1]["bound"], r["dimensions"][j][2]["bound"])
            for r in result
        )
        assert all(x[1] < y[0] for x, y in pairwise(ordered))
    return result

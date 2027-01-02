"""One-sided open limits on the right endpoint, permitting all reference words."""

from fractions import Fraction as Q
from itertools import pairwise

from ..sixtyfour import movement_strip as o
from ._write import emit

m = o.m
z = m.z
UP = Q(596501137, 332150625)


def cells(end):
    src = o.read("movement_fifteen", 62)["cells"]
    c = [(Q(src[i][0], 10000), Q(src[i][1], 10000)) for i in o.KEEP]
    return c[:-1] + [(c[-1][0], end)]


def image(x, w):
    return (3 ** w.count("1") * x + z.old.update(0, 0, w)) / (1 << len(w))


def run():
    broad = m.allowed(cells(Q("1.8")))
    P = []
    for i, (l, h) in enumerate(cells(Q("1.78"))):
        choices = [v for v in broad if l <= v[1] and h >= v[0]]
        for x in sorted({l, h, *(a for a, b, w, j in choices if l <= a <= h)}):
            P.append(
                (min((image(x, w), w) for a, b, w, j in choices if a < x < b), i, x)
            )
    (low, u), i, x = max(P)
    assert Q("1.78") < low < Q("1.79")
    print(low, float(low), i, x, u, flush=True)
    lo = cells(low)
    hi = cells(UP)
    free = m.solve(m.compulsory(lo, broad)[0])
    fixed = {
        r["sample"]["trail"][0][0] for r in o.read("movement_fifteen", 62)["entries"]
    }
    print(len(free), flush=True)
    rights = m.allowed(lo)
    assert not any(a < x < b for a, b, *_ in rights)
    assert not any(a < UP < b for a, b, *_ in broad)
    eps = Q(1, 10**18)
    narrowed = m.allowed(cells(low + eps))
    s = cells(UP - eps)
    need = m.compulsory(s, narrowed)[0]
    W = fixed | set(m.solve([r for r in need if not fixed & r]))
    print(len(W), sorted(W), flush=True)
    cert = m.certify(s, W, narrowed)
    print("cert", len(cert), flush=True)
    repairs = []
    for idx, (i, j, l, h, w, *v) in enumerate(cert):
        l, h = Q(l), Q(h)
        a, b = next(
            (a, b) for a, b, q, d in broad if q == w and d == j and a < l < h < b
        )
        if i == 5 and h >= UP - eps:
            h = UP
            assert h <= b
            repairs.append([idx, "top"])
        if image(h, w) > lo[j][1]:
            if j != 5:
                raise AssertionError
            h = (lo[j][1] * (1 << len(w)) - z.old.update(0, 0, w)) / 3 ** w.count("1")
            repairs.append([idx, "target"])
        assert z.rivals(l, h, w) == z.rivals(Q(cert[idx][2]), Q(cert[idx][3]), w)
        cert[idx][3] = str(h)
    print("repaired", repairs, flush=True)
    for i, (a, b) in enumerate(hi):
        charts = [r for r in cert if r[0] == i]
        assert Q(charts[0][2]) < a and Q(charts[-1][3]) >= b
        for L, R in pairwise(charts):
            assert Q(L[3]) > Q(R[2]), (L, R)
    return {
        "minimum": [str(low), str(x), u],
        "sup": str(UP),
        "forced": list(free),
        "chart": cert,
        "extend": repairs,
    }


if __name__ == "__main__":
    emit(run)

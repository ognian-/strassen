"""Independent arc checks and rational triangles inside every integer bracket."""

from fractions import Fraction as Q

from ..fiftythree._bounds import D, band
from ..fiftythree.tangencies import candidate, contact_check, point
from ..fortyseven.common import get
from ._parametric import active, num, width
from .common import old


def stage(m, n, panel):
    crossings = next(s["crossings"] for s in panel if s["m"] == m)
    for row in crossings:
        lo, hi = row["n"]
        if n * 10**40 < lo:
            return row["transition"][0]
        assert n * 10**40 > hi
    return "H"


def triangle(m, n, kind):
    low, high = width(m, Q(n), kind, 30)
    a, b = width(m, Q(n), kind, 52)
    assert low < a < b < high
    q = active(m, num(n), band(a, b), kind)
    # J remains when width shrinks. Increase x slightly for this corner.
    params = [Q(x.l + x.h, 2 * D) for x in q["T"]]
    if kind == "J":
        params[0] += (a - low) / 10000
    small = num(low)
    other = candidate(m, n, small) if n == 15 else None
    S, y = (point(m + small, other[3]), other[3]) if other else (None, None)
    checks = contact_check(m, n, small, list(map(num, params)), S, y, True)
    signs = [active(m, num(n), num(x), kind)["root"] for x in (low, high)]
    assert signs[0].l > 0 and signs[1].h < 0
    return {
        "m": m,
        "n": n,
        "kind": kind,
        "w": band(low, high).report(30),
        "signs": [h.report(50) for h in signs],
        "inner": list(map(str, params)),
        "corners": checks[0],
        "extrema": checks[1],
    }


def run(times, inputs):
    panel = get("trianglepath", inputs)
    result = []
    for m in (16, 18, 19):
        for n in range(15, 33):
            h = triangle(m, n, stage(m, n, panel))
            result.append(h)
    for h in old("tangencies"):
        q = next(t for t in result if (t["m"], t["n"]) == (h["m"], h["n"]))
        assert q["w"] == h["w"]
    return result

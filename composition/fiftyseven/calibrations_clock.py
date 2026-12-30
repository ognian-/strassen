"""Independent exact guard boxes beyond both LVII calibration boundaries."""

from types import FunctionType

from gmpy2 import mpq as Q

from ..fiftyfive._driftwall import old, screen
from ..fiftysix import twoscales as t


def adapt(f, box):
    """Reuse a function on a local dictionary, without mutating earlier modules."""
    return FunctionType(f.__code__, box, f.__name__, f.__defaults__)


def window():
    b = vars(t).copy()
    b.update(
        LB=48242600, L=Q(".48242600"), H=Q(".038"), R8=Q(".0000001"), R12=Q(".0038")
    )
    for name in ["rank", "guards", "shield", "controls4", "radius", "far"]:
        b[name] = adapt(b[name], b)
    b["strict_left"] = adapt(t.strict_left, {**t.strict_left.__globals__, "L": b["L"]})
    return b


def check(box):
    H = box["H"]
    a, b = box["R8"], box["R12"]
    assert box["guards"]()
    intervals = [(Q(0), Q(1))]
    rejects = old("clocks")["reject"][:-1] + [[13, str(H), 0]]
    for j, h, _ in rejects:
        assert Q(h) <= H
        choices = screen(t.jobs()[j], Q(h))
        intervals = [
            (max(u, j0), min(v, j1))
            for u, v in intervals
            for j0, j1 in choices
            if max(u, j0) < min(v, j1)
        ]
    assert len(intervals) == 1 and t.LOW < intervals[0][0] < intervals[0][1] < t.R
    counts = [0, 0, 0]
    for j, U in enumerate(t.jobs()):
        n, bad = box["shield"](U, int(t.DEN * a), int(t.DEN * b), t.J)
        counts[0] += n
        for left, right, *keys in bad:
            assert keys[1:] == [(8, 1), (1, 1), (9, 1)], (j, keys)
            if left >= H:
                assert j in t.EARLY + t.LATE and keys[0] == (12, 1), (j, keys)
                counts[2] += 1
            else:
                assert (
                    t.E0 <= left < right <= t.E1
                    and j in t.EARLY
                    and keys[0] in ((9, -1), (10, -1))
                ), (j, float(left), float(right), keys)
                counts[1] += 1
    return counts


def quote(b, cap, alpha, beta):
    f = t.adverse(None, alpha, beta)
    u, v = b["strict_left"](f, cap)
    assert b["L"] < u < v < t.R
    assert t.val(f, u) < 0 <= t.val(f, v)
    assert t.prev(v, cap) == u
    return u, v


def silent(b, cap):
    # l is included, r excluded except when clipping strictly within a plateau.
    lo, hi = t.R8, b["R8"]
    q, _ = quote(b, cap, lo, 0)
    count = 0
    intervals = []
    while lo <= hi:
        count += 1
        u = t.onset(q, t.EPS)
        v = t.onset(q, 0)
        if u > lo:
            assert v > u
            periods = (str(lo), str(min(u, hi)), str(q), u > hi)
            intervals.append(periods)
            assert all(quote(b, cap, lo, s)[0] == q for s in (0, t.EPS))
        assert lo < v
        lo = v
        q = t.prev(q, cap)
    return {"plateaus": count, "silent": len(intervals), "intervals": intervals}


def crossing(b, cap):
    # Show that the old purchase and lower height are both really crossed.
    lines = []
    for a, d, k in [(b["R8"], t.R20, 20), (t.EPS, b["R12"], 12)]:
        choices = [quote(b, cap, i, j) for i, j in [(a, t.EPS), (0, t.EPS), (a, 0)]]
        x, y, z = (u for u, v in choices)
        assert x <= min(y, z)
        if k == 20:
            assert x < t.L and z < t.L
            assert b["radius"](20, z, a, d)[1] < b["radius"](20, y, 0, d)[0]
        else:
            assert b["radius"](12, y, 0, d)[1] < t.H
            assert x < y <= z
            U = t.jobs()[18]

            def gap(h, z=z, a=a, y=y, U=U):
                return (
                    (t.budget(18, 12, h, z, a) - t.budget(18, 12, h, y, 0))
                    * h
                    * (U[9][0] + h * U[9][1])
                )

            h = b["H"]
            assert all(
                (val > 0 if y < z else val < 0)
                for val in (
                    gap(h),
                    gap(t.J),
                    4 * gap((h + t.J) / 2) - gap(h) - gap(t.J),
                )
            )
        for u, w in [(x, a), (y, 0), (z, a)]:
            b["far"](u, w, d, k, k)
        # Exact physical failure at the early wall for each rational successor.
        for (u, v), (p, r) in zip(
            choices, [(a, t.EPS), (0, t.EPS), (a, 0)], strict=True
        ):
            for q in (u, v):
                h = t.adverse(q, p, r)
                X = t.jobs()[1]
                A = [
                    abs(x + h * (y + q * z * (1 + {8: -p, 9: r}.get(i, 0))))
                    for i, (x, y, z) in enumerate(X)
                ]
                B = sorted([abs(x + h * y) for x, y, z in X], reverse=True)
                assert A[9] == A[10] == sorted(A, reverse=True)[4] and A[8] == max(A)
                assert (A[9] * B[0] < A[8] * B[4]) == (q == u)
        lines.append(
            {
                "k": k,
                "pairs": [list(map(str, v)) for v in choices],
                "radius": [
                    t.frame(b["radius"](k, u, w, d))
                    for u, w in [(x, a), (y, 0), (z, a)]
                ],
                "messages": (1 + (x != z) if k == 20 else 2 + (y != z)),
            }
        )
    return {"cap": cap, "endpoints": lines, "swallow": silent(b, cap)}


def run(times=None, inputs=None):
    b = window()
    counts = check(b)
    result = [crossing(b, n) for n in t.CAPS]
    return {"counts": counts, "experiments": result}

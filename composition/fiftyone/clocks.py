"""Exact first-failure brackets using the top and fifth absolute forms."""

from fractions import Fraction as Q
from itertools import combinations, pairwise

from ..forty.clocks import instances
from .common import past


def source():
    def simple(A, B, C):
        return list(zip(A, B, C))

    from ..fortytwo.common import get

    forms = [
        job
        for job, ref in zip(instances(arrange=simple), get("clocks"), strict=True)
        if sum(map(Q, ref[-1][0][:2]))
    ]
    for h, ((i, j, k, t, f, *_), job) in enumerate(
        zip(past(48, "clocks"), forms, strict=True)
    ):
        assert job[:3] == [i, j, k]
        T = Q(t)
        L = []
        for a, b, c in job[3]:
            b -= a
            c -= a
            if not f:
                b, c = c, b
            L.append(
                (
                    a * T.denominator + T.numerator * c,
                    T.denominator * c,
                    T.denominator * (b - c),
                )
            )
        yield [h, i, j, k], 1 - T, L


def pieces(L, h):
    # take positive and negative copies. Keep possible members of the top five.
    L = [(s * x, s * y) for x, y in L for s in (-1, 1)]
    low = sorted(min(x, x + y * h) for x, y in L)[-5]
    L = [(x, y) for x, y in L if max(x, x + y * h) >= low]
    pts = {Q(0), h}
    for (x, y), (a, b) in combinations(L, 2):
        if b != y and 0 < (v := Q(x - a, b - y)) < h:
            pts.add(v)

    def pick(t):
        R = sorted(L, key=lambda z: z[0] * t.denominator + t.numerator * z[1])
        return R[-5], R[-1]

    return pts, pick


def first(L, q, h):
    A, B = [pieces([(x, Q(y + z * t)) for x, y, z in L], h) for t in (q, 0)]

    def mul(p, r):
        return (p[0] * r[0], p[0] * r[1] + p[1] * r[0], p[1] * r[1])

    for l, r in pairwise(sorted(A[0] | B[0])):
        u, v = A[1]((l + r) / 2)
        x, y = B[1]((l + r) / 2)
        a, b, c = [s - t for s, t in zip(mul(u, y), mul(v, x))]

        def D(t, a=a, b=b, c=c):
            return a + t * (b + t * c)

        if not l and (a > 0 or a == 0 and (b > 0 or b == 0 and c >= 0)):
            return [0, 0]
        if c < 0 and l < (-b / (2 * c)) < r and D(-b / (2 * c)) >= 0:
            r = -b / (2 * c)
        if D(r) >= 0:
            while r - l > Q(1, 10**15):
                m = (l + r) / 2
                if D(m) < 0:
                    l = m
                else:
                    r = m
            return l, r


def narrow(L, h, hi):
    # For each possible denominator |row|, count the magnitudes strictly
    # below its scaled value. A witness works iff the maximum does.
    F = [(x * h.denominator + y * h.numerator, z * h.numerator) for x, y, z in L]
    W = sorted(abs(x) for x, y in F)
    c, d = W[-5], W[-1]
    out = []
    floor = max(min(i * a, i * (a + b)) for a, b in F for i in (-1, 1))
    for a, b in F:
        for i in (-1, 1):
            if max(i * a, i * (a + b)) < floor or max(i * a, i * (a + b)) <= 0:
                continue
            events = []
            for x, y in F:
                l, r = Q(0), hi
                for j in (-1, 1):
                    v = i * a * c - j * x * d
                    w = i * b * c - j * y * d
                    if v <= 0 and v + w <= 0:
                        r = l
                        break
                    if w > 0 and v < 0:
                        l = max(l, Q(-v, w))
                    if w < 0 and v + w < 0:
                        r = min(r, Q(-v, w))
                if l < r:
                    events.extend([(l, 1), (r, -1)])
            count = 0
            for z, e in sorted(events):
                if e > 0 and count == len(F) - 5:
                    start = z
                count += e
                if e < 0 and count == len(F) - 5 and start < z:
                    out.append((start, z))
    # Keep closures of open cells. Strict success is open, so excluding
    # isolated points from their intersections is safe for an upper bound.
    intervals = []
    for l, r in sorted(out):
        if not intervals or intervals[-1][1] < l:
            intervals.append((l, r))
        else:
            intervals[-1] = (intervals[-1][0], max(intervals[-1][1], r))
    return intervals


def run(times, inputs):
    S = list(source())
    bound = min(t for i, t, L in S)

    def lower(q, h):
        return min(
            [(p[0], p[1], j) for j, t, L in S if (p := first(L, q, h))] or [(h, h, [])]
        )

    a, b, j = lower(Q(9, 10), min(bound, Q(1, 50000)))
    assert a < b and a > 0, (float(a), float(b), j, float(bound))
    # A finite set of necessary heights found by cutting the remaining
    # slope intervals. Job indices use the filtered archive order.
    grid = [(123, h) for h in (1560, 21800, 31000)]
    grid += [
        (13, h)
        for h in (
            36500,
            28920,
            28940,
            28960,
            28980,
            29020,
            29060,
            29100,
            29160,
            29240,
            29360,
            29500,
            29680,
        )
    ]
    grid += [(1, h) for h in (32000, 33000, 34500, 29078, 29085)]
    probes = [(i, Q(h, 10**6)) for i, h in grid]
    e = 10
    while e < 215000:
        probes.append((1, Q(28885161 + e, 10**9)))
        e = e * 5 // 4
    v = Q(390419, 10**7)
    probes.append((13, v))
    active = [(Q(0), Q(1))]
    cuts = []
    assert v < bound
    for i, h in probes:
        sub = narrow(S[i][2], h, Q(1))
        active = [
            (max(x, u), min(y, w))
            for x, y in active
            for u, w in sub
            if max(x, u) < min(y, w)
        ]
        cuts.append([i, str(h), len(active)])
    assert not active, [(float(x), float(y)) for x, y in active]
    q = Q(482426206, 10**9)
    u, w, k = lower(q, v)
    assert 0 < u < w < v and v - u < Q(15, 10**8)
    return {
        "radius": [str(a), str(b), j],
        "bound": str(bound),
        "upper": str(v),
        "reject": cuts,
        "slope": str(q),
        "trial": [str(u), str(w), k],
    }

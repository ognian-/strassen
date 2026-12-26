"""Independent coefficient bounds for all signed clocks."""

from functools import cache
from itertools import combinations, pairwise

from gmpy2 import mpq as Q
from gmpy2 import mpz as Z

from ..fiftyone.clocks import source
from ..fiftytwo.clocks import H0, J, old

DEN = 10**11
LB, UB = 48242613, 48242625
L, R = Q(LB, 10**8), Q(UB, 10**8)
E0, E1 = Q(28884, 10**6), Q(28886, 10**6)
W0 = Q(390415, 10**7)
EARLY = (1, 3, 6, 10, 42, 60, 64, 68, 72)
LATE = (13, 15, 18, 22, 47, 76, 80, 84, 88)


@cache
def jobs():
    s = [[(Z(x), Z(y), Z(z)) for x, y, z in U] for (_, h, U) in source() if h > J]
    assert len(s) == 134 and all(len(U) == 22 for U in s)
    return s


def screen(U, h):
    """Favorable bounds at one necessary height, with independent rows."""
    n, m = Z(h.numerator), Z(h.denominator)
    t = [((x * m + n * y) * DEN, n * z * DEN, abs(n * z)) for x, y, z in U]
    V = sorted(abs(x) for x, y, b in t)
    # Optimistic signed top, lower envelopes of signed competitors.
    c, d = V[-5], V[-1]
    out = []
    zero, one = Q(0), Q(1)
    floor = max(min(i * a, i * (a + b) - e) for a, b, e in t for i in (-1, 1))
    for a, b, e in t:
        for i in (-1, 1):
            if max(i * a, i * (a + b) + e) < max(floor, 0):
                continue
            events = []
            for x, y, f in t:
                l, r = zero, one
                for j in (-1, 1):
                    v = i * a * c - j * x * d
                    w = (i * b + e) * c - (j * y - f) * d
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
            for z, k in sorted(events):
                if k > 0 and count == len(t) - 5:
                    start = z
                count += k
                if k < 0 and count == len(t) - 5 and start < z:
                    out.append((start, z))
    intervals = []
    for l, r in sorted(out):
        if not intervals or intervals[-1][1] < l:
            intervals.append((l, r))
        else:
            intervals[-1] = (intervals[-1][0], max(intervals[-1][1], r))
    return intervals


def necessary():
    s = jobs()
    boxes = [(Q(0), Q(1))]
    cuts = old("clocks")["reject"][:-1] + [[13, str(H0), 0]]
    counts = []
    for i, w, _ in cuts:
        candidates = screen(s[i], Q(w))
        boxes = [
            (max(u, x), min(v, y))
            for x, y in boxes
            for u, v in candidates
            if max(u, x) < min(v, y)
        ]
        counts.append(len(boxes))
    assert len(boxes) == 1 and L < boxes[0][0] < boxes[0][1] < R
    return counts, [str(h) for h in boxes[0]]


def envelope(U, private=None):
    d = 10**8 * DEN
    out = [[], [], []]
    for i, (x, y, z) in enumerate(U):
        amount = 1 if private is None else private * (i >= 20)
        a = LB * (DEN - amount)
        b = UB * (DEN + amount)
        for s in (-1, 1):
            for k, h in enumerate(
                (max(a * s * z, b * s * z), min(a * s * z, b * s * z), 0)
            ):
                out[k].append((s * x * d, s * y * d + h, (i, s)))
    return out


def cuts(F, k, last=J):
    m, n = last.numerator, last.denominator
    v = sorted(n * x + min(0, m * y) for x, y, g in F)[-k]
    F = [z for z in F if n * z[0] + max(0, m * z[1]) >= v]
    E = {Q(0), last}
    for (x, y, _i), (a, b, _j) in combinations(F, 2):
        if y != b and 0 < (u := Q(a - x, y - b)) < last:
            E.add(u)

    def win(t):
        return sorted(F, key=lambda r: r[0] * t.denominator + r[1] * t.numerator)[-k]

    return E, win


def mul(u, v):
    return [u[0] * v[0], u[1] * v[0] + u[0] * v[1], u[1] * v[1]]


def coeff(u, v, w, z):
    return [x - y for x, y in zip(mul(u, z), mul(v, w), strict=True)]


def controls(coef, a, b):
    A, B, C = coef
    # Positive denominators. Return the doubled middle control.
    p, q, r, s = a.numerator, a.denominator, b.numerator, b.denominator
    return (
        A * q * q + p * (B * q + p * C),
        A * s * s + r * (B * s + r * C),
        2 * A * q * s + (p * s + q * r) * B + 2 * p * r * C,
    )


def check(U, private=None, last=W0):
    F, G, P = envelope(U, private)
    data = [cuts(t, i) for t, i in ((F, 5), (G, 1), (P, 5), (P, 1))]
    E = sorted(set.union(*(a for a, r in data)) | {E0, E1, last})
    fail = []
    for a, b in pairwise(E):
        t = (a + b) / 2
        u, v, w, z = (win(t) for e, win in data)
        assert v[0] + a * v[1] > 0 and v[0] + b * v[1] > 0
        vals = controls(coeff(u, v, w, z), a, b)
        assert a or not vals[0]
        if (a and vals[0] >= 0) or vals[1] >= 0 or vals[2] >= 0:
            assert (E0 <= a < b <= E1) or last <= a
            fail.append(
                [
                    int(a >= last),
                    [a >= E0, a >= last],
                    u[2],
                    v[2],
                    w[2],
                    z[2],
                    [int(x >= 0) for x in vals],
                ]
            )
    return len(E) - 1, fail

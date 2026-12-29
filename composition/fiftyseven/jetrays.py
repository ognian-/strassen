"""Separation of the two triangular phase words at every size."""

from collections import Counter
from fractions import Fraction as Q
from math import gcd, lcm

from ..fiftysix import sixthjet as sj
from .thirdphase import pair


def summary(h, m, direction=1):
    left, right = pair(6 * h)
    I, J = [
        sj.profile(sj.wave(w, sj.CLOCKS[0], b)[::direction])
        for w, b in ((left, m), (right, 1 - m))
    ]
    assert I[0] == J[0] == 0
    shift = (2 - 4 * m) * direction
    assert [(z + shift, r) for z, r in I[3]] == list(J[3])
    V = sj.wave(right, sj.CLOCKS[0], 1 - m)
    assert sum(V[:7]) * direction == shift
    assert (
        sum(c**2 for c in Counter(a for a, _ in I[3]).values())
        == 108 * h * h - 36 * h + 22
    )
    B = sum((Q(2) ** (3 * a - b) for a, b in I[3]), Q())
    P = I[4] - J[4] / Q(2) ** (5 * shift)
    T = I[5] - J[5] / Q(2) ** (5 * shift)
    return I[1], I[2], B, P, T, P * I[2] - T * I[1]


def polynomial(x, y, z):
    den = lcm(*(v.denominator for v in (x, y, z)))
    r, s, t = [int(v * den) for v in (x, y, z)]
    a = (t - 2 * s + r) // 2
    b = s - r - 5 * a
    c = r - 4 * a - 2 * b
    assert [(a * h * h + b * h + c) for h in (2, 3, 4)] == [r, s, t]
    return a, b, c, den


def short(m, direction):
    D = [summary(h, m, direction) for h in range(2, 8)]
    rows = [polynomial(*q) for q in zip(*D[:3], strict=True)]
    assert all(not a for a, *_ in rows[:-1])
    for h, v in enumerate(D, 2):
        assert [Q(a * h * h + b * h + c, d) for a, b, c, d in rows] == list(v)
    _, a, b, _c = rows[2]
    d, e, f, _ = rows[-1]
    g = gcd(a, b)
    assert g == 21 and all(z % g == 0 for z in (d, e, f))
    a, b, d, e, f = [v // g for v in (a, b, d, e, f)]
    res = abs(b * b * d - a * b * e + a * a * f)
    assert b % 2 and a % 2 == 0 and a % 61 == 0 and b % 61
    z = res // (res & -res)
    assert z == 61**2 * 14805
    candidates = [q for q in range(b + 2 * a, 14806, a) if 14805 % q == 0]
    assert not candidates
    return [rows, res, candidates]


def signature(h, m, direction):
    out = []
    for w in pair(6 * h):
        e = sj.wave(w, sj.CLOCKS[1], m)[::direction]
        k = 0
        U = V = 0
        for a in e:
            U += pow(2, 2 * k - a, 4095)
            V += pow(4, k, 4095)
            k += a
        assert k == (-12 * h + 18, -6, 12 * h - 12)[m]
        out.append((U % 4095, V % 4095))
    return out


def ordinary(m, h, direction):
    A, B, C = [signature(i, m, direction) for i in (h, h + 3, h + 6)]
    for a, b, c in zip(A, B, C, strict=True):
        assert all((u + w - 2 * v) % 4095 == 0 for u, v, w in zip(a, b, c, strict=True))
    bad = []
    for j in range(6):
        s = 4**j
        z = [(v - t * s) % 4095 for v, t in zip(*A, strict=True)]
        d = [(v - t * s - w) % 4095 for v, t, w in zip(*B, z, strict=True)]
        bad.append(
            sum(
                (z[0] + i * d[0]) % 4095 == 0 and (z[1] + i * d[1]) % 4095 == 0
                for i in range(4095)
            )
        )
    assert not any(bad)
    return [m, h, A, B, bad]


def both(direction):
    # The only cross-clock-origin multiplier ties on the ordinary clock.
    T = [signature(2, m, direction) for m in (0, 1)]
    for i in (0, 1):
        for j in range(6):
            assert any(
                (v - t * 4**j) % 4095 for v, t in zip(T[i][0], T[1 - i][1], strict=True)
            )
    shortcases = [short(m, direction) for m in (0, 1)]
    counts = []
    for h in range(2, 9):
        for m in (0, 1):
            t = sj.profile(sj.wave(pair(6 * h)[0], sj.CLOCKS[0], m)[::direction])[3]
            counts.append([h, m, sorted(Counter(t).items())])
    return {
        "shortcut": shortcases,
        "occupation": counts,
        "ordinary": [ordinary(m, h, direction) for m in range(3) for h in (2, 3, 4)],
        "exception": T,
    }


def run(times, inputs):
    return [both(i) for i in (1, -1)]

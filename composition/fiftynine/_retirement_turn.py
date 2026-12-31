"""Independent checks for the all-length triangle construction in §3."""

import itertools
from fractions import Fraction as F

from ..fiftyeight.choicesoffset import move


def prepare(q, Q):
    # A full period of pair sums without transfer is enough to test the
    # spacing conclusion. Everything remains in integer grid units here.
    assert Q % 2 and Q % 3
    x = [0] * (2 * q)
    cap = [3 * j // 2 for j in range(2 * q + 1)]
    p = [0] * q
    fresh = 0
    for t in range(1, 2 * Q * (1 + q**3 * Q) + 1):
        x = move(x, 1, cap, Q)
        z = [a + b for a, b in zip(x[::2], x[1::2])]
        fresh = fresh + 1 if all(b == a + 3 for a, b in zip(p, z)) else 0
        p = z
        if fresh == 2 * Q:
            assert all(1 <= 7 * Q - 2 * (b - a) <= 10 for a, b in itertools.pairwise(p))
            return x, t
    raise AssertionError("excess preparation duration")


def phase(q, r):
    h = F(2, r + 1)

    def eligible(alpha):
        return [i for i in range(q) if 0 < (alpha - i * h) % 2 < 2 - h]

    start = 2 - 3 * h / 2
    if r.denominator != 1:
        start = max(
            (F(2 * i + 1, 2 * h.denominator) for i in range(2 * h.denominator)),
            key=lambda t: len(eligible(t)),
        )
    active = eligible(start)
    assert len(active) == q - q // (r + 1)
    return start, active


def trial(q, changes=(), Q=20011, pre=None, r=3):
    assert r > 1
    m = F(r - 1, 2)
    h = F(1, m + 1)
    start, active = phase(q, r)
    if pre is None:
        # A labelled synthetic start in the target spacing band, used for
        # checking later stages independently of the preparation length.
        pre = []
        for j in range(q):
            a, b = divmod(j * ((4 - h) * Q - 3 * h), 2 * Q)
            pre.extend((a * Q + max(0, b - Q), a * Q + min(b, Q)))
    x = [F(v, Q) for v in pre]
    cap = [r * (j // 2) + m * (j % 2) for j in range(2 * q + 1)]
    B = h * min(1, m) / (100 * r * Q)

    def sums():
        return [v + w for v, w in zip(x[::2], x[1::2])]

    def slopes():
        y = sums()
        return [b - a for a, b in itertools.pairwise(y)]

    def play(a, i=None, d=None):
        nonlocal x
        assert 0 < a < h
        y = [v + r * a for v in sums()]
        if i is not None:
            y[i] -= d
            y[i + 1] += d
        x = move(x, a, cap, 1)
        assert y == sums()
        A = []
        for j, (u, v) in enumerate(zip(x[::2], x[1::2])):
            k, t = divmod(u + v, 2)
            w = k + max(0, t - 1) - u
            assert w >= 0 and (w == 0) == (u.denominator == 1 or v.denominator == 1)
            assert v - u <= 1
            if u // 1 != v // 1:
                assert v % 1 <= (1 - h) * (u % 1)
            A.append(w)
        assert all(t < 4 - h for t in slopes())
        assert sum(k.denominator == 1 for k in x) >= q // (r + 1)

    def common(residue):
        val = 3 + (residue - 3) % 2
        for j in range(5):
            play(val / (5 * r))

    init = slopes()
    pulse = [(5 + i in changes) * B / 10 + 3 * B / 2 for i in range(q - 1)]
    for i, d in enumerate(pulse):
        common(1 - sums()[i + 1])
        gap = 4 - h - slopes()[i]
        play((2 - h - gap - B) / r)
        play((B + d) / m, i, d)
    assert slopes() == [
        t
        + 2 * d
        - (pulse[i - 1] if i else 0)
        - (pulse[i + 1] if i + 1 < len(pulse) else 0)
        for i, (t, d) in enumerate(zip(init, pulse))
    ]
    # A fixed total modulo 2q, including the end correction from pulses.
    normal = [3 * B / 2] * (q - 1)

    def corrected(ts):
        return [
            a + 2 * s - (ts[i - 1] if i else 0) - (ts[i + 1] if i + 1 < len(ts) else 0)
            for i, (a, s) in enumerate(zip(init, ts))
        ]

    first = (
        1
        + start
        + sum(
            (
                (q - i - 1) * (a - c)
                for i, (a, c) in enumerate(zip(corrected(normal), slopes()))
            ),
            F(0),
        )
        / q
    )
    target = [first]
    for s in slopes():
        target.append(target[-1] + s)
    phases = [(y - 1) % 2 for y in target]
    b = {i: B * (F(3, 2) + F(1, 10) * (100 + i in changes)) for i in active}
    Z = sorted((phases[i] + b[i] for i in active), reverse=True) + [0]
    common(first - sums()[0] - Z[0])
    for u, v in itertools.pairwise(Z):
        play((u - v) / r)
    assert (sums()[0] - first) % 2 == 0
    for i in active:
        k = (sums()[i] - 1) // 2
        assert x[2 * i] == k + (phases[i] + b[i]) / (2 - h)
        assert x[2 * i + 1] == k + 1 + (1 - h) * (phases[i] + b[i]) / (2 - h) - b[i]
    old = x[:]
    play(B)
    for i in active:
        assert (
            x[2 * i] == old[2 * i] + (m + 1) * B
            and x[2 * i + 1] == old[2 * i + 1] + m * B
        )
    return x

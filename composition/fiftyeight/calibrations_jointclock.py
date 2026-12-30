"""Changing both signed windows together. What if the errors share a sign?"""

from fractions import Fraction
from itertools import product
from math import lcm

from gmpy2 import mpq as Q

from ..fiftyseven.calibrations_clock import quote, t, window
from ..fiftysix.paidshift import regime
from ..fortyseven.common import past


def onset10():
    f, g = (t.adverse(None, i, 0, t.EPS) for i in [0, 1])
    d = lcm(*(x.denominator for x in (*f, *g)))
    A = [int(x * d) for x in f]
    B = [int((y - x) * d) for x, y in zip(f, g, strict=True)]

    def at(q, raw=False):
        m, n = q.numerator, q.denominator

        def value(V):
            return (V[0] * n + V[1] * m) * n + V[2] * m * m

        pair = (-value(A), value(B))
        return pair if raw else Q(*pair)

    return at


def simultaneous(n, base):
    b = window()
    first, last = t.R8, b["R8"]
    s10 = onset10()
    start, successor = quote(b, n, first, 0)
    y = quote(b, n, 0, t.EPS)[0]
    assert start < y
    # z(q) intervals. Count which portion permits a single message,
    # first with arbitrary errors, then with one common signed offset.
    hold = []
    totals = [0, 0]
    counts = [0, 0]
    q = start

    # Keep onset fractions unreduced during the traversal. Their
    # numerator and denominator have thousands of bits.
    def positive(pair):
        u, v = pair
        assert v
        return (u, v) if v > 0 else (-u, -v)

    def lt(x, y):
        return x[0] * y[1] < x[1] * y[0]

    left = (first.numerator, first.denominator)
    end = (last.numerator, last.denominator)
    number = 0
    while not lt(end, left):
        number += 1
        i, j, h = (
            positive(t.raw(q, t.EPS)),
            positive(s10(q, True)),
            positive(t.raw(q, 0)),
        )
        assert lt(i, j) and lt(j, h) and lt(left, h)
        for k, r in enumerate([i, j]):
            if lt(left, r):
                counts[k] += 1
                u, v = end if lt(end, r) else r
                totals[k] += int(10**23 * (u * left[1] - v * left[0]) // (v * left[1]))
        if not lt(left, i) and lt(left, j) and not hold:
            hold = [str(Q(*left)), str(min(Q(*j), last)), str(q), str(successor)]
        left = h
        successor, q = q, t.prev(q, n)
    assert [number, counts[0]] == [base["plateaus"], base["silent"]]
    # The joint purchase x can be just below the very last z.
    while True:
        i, j = t.onset(q, t.EPS), s10(q)
        assert i < j
        if i > last:
            break
        q = t.prev(q, n)
    # Strict physical successor test for pair 8,10. Pair 8,9 goes the
    # other way at the same chosen slope for an interior new hold.
    samples = []
    for a in (first, Q(hold[0]), last):
        alpha, _beta = quote(b, n, a, t.EPS)
        x, y = b["strict_left"](t.adverse(None, a, 0, t.EPS), n)
        z = quote(b, n, a, 0)[0]
        assert alpha <= x <= z
        for w, slack in ((x, True), (y, False)):
            h = t.adverse(w, a, 0, t.EPS)
            X = t.jobs()[1]
            A = [
                abs(u + h * (v + w * r * (1 - {8: a, 10: t.EPS}.get(i, 0))))
                for i, (u, v, r) in enumerate(X)
            ]
            B = sorted([abs(u + h * v) for u, v, r in X], reverse=True)
            assert A[9] == A[10] == sorted(A, reverse=True)[4] and A[8] == max(A)
            assert (A[9] * B[0] < A[8] * B[4]) == slack
        for w in {alpha, x, z}:
            for d in [t.R12, b["R12"]]:
                b["far"](w, a, d, 12, 12)
        samples.append([str(v) for v in (a, alpha, x, y, z)])
    assert Q(samples[1][1]) < Q(samples[1][2]) == Q(samples[1][4])
    return {
        "cap": n,
        "plateaus": number,
        "silent": counts,
        "lower measure": totals,
        "new": hold,
        "checks": samples,
    }


def missing():
    cases = []
    for k, j in product(range(11), [False, True]):
        t0 = Fraction(1, 8)
        l = Fraction(1, 4)
        raw = regime(11, k + t0, -l, l, j)
        split = regime(11, k + t0, -t0, l, j)
        assert split == regime(11, k + t0, 0, l, j)
        assert raw == regime(11, k + t0, -t0 - Fraction(1, 64), t0 + Fraction(1, 64), j)
        if raw and split and raw[-1] > split[-1]:
            gain = raw[-1] - split[-1]
            cases.append([k, j, raw, split, 1 // gain + 1, 2 // gain + 1])
    return cases


def run(times, inputs):
    hist = past(57, "calibrations_clock")
    assert hist["counts"] == [9831, 18, 36]
    return {
        "joint": [
            simultaneous(n, b["swallow"])
            for n, b in zip(t.CAPS, hist["experiments"], strict=True)
        ],
        "lost": missing(),
    }

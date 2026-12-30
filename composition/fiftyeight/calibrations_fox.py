"""First full target region and exact optimum on the protected low-gain pair."""

from itertools import product

from gmpy2 import mpq as Q

from ..fiftyseven.calibrations_fox import cells as open_cells
from ..fiftythree._fox import bank, dot, half, primitive, tops, unpack
from ..fortyseven.common import past


def contact(a, b):
    K, A, B = bank()
    for x, y in product((-1, 1), repeat=2):
        l = [x * t - u for t, u in zip(K[11], A[12], strict=True)]
        r = [
            y * a.numerator * t - a.denominator * u
            for t, u in zip(A[23], A[12], strict=True)
        ]
        w = primitive(
            tuple(l[i - 2] * r[i - 1] - l[i - 1] * r[i - 2] for i in range(3))
        )
        if w[0] < 0:
            w = tuple(-t for t in w)
        if not (0 < w[1] < w[0] and 0 < w[2] < w[0]):
            continue
        D = max(abs(dot(t, w)) for t in K)
        val = abs(dot(A[12], w))
        q = Q(val, D)
        if not Q(2502, 100000) < q < Q(2503, 100000):
            continue
        assert val == abs(dot(K[11], w)) == a * abs(dot(A[23], w))
        major = [i for i, t in enumerate(K) if abs(dot(t, w)) > val]
        strong = [
            i
            for i, t in enumerate(A)
            if i not in (15, 26)
            and (b if i == 35 else a if i == 23 else 1) * abs(dot(t, w)) > val
        ]
        if len(major) != 4 or len(strong) > 2:
            continue
        assert all(abs(dot(A[i], w)) <= val for i in unpack(B[0]))
        return q, w, major, strong
    raise AssertionError("no exact contact")


def cut(w, row):
    v = [dot(row, u) for u in w]
    if min(v) < 0:
        yield False, half(w, [-x for x in v]) if max(v) > 0 else w
    if max(v) > 0:
        yield True, half(w, v) if min(v) < 0 else w
    assert min(v) < 0 or max(v) > 0


def polygon(q):
    K, A, _B = bank()
    labels = [i for i in range(len(A)) if i not in [15, 26, 23, 35]]
    # Absolute values of 23 and 35 are affine on the resulting cells.
    for i, _, top, P in tops():
        assert i < 0
        parts = [(P, 0, 0)]
        for j, t in enumerate(K + [A[i] for i in labels]):
            for sign in (-1, 1):
                line = primitive(
                    tuple(
                        sign * x * q.denominator - y * q.numerator
                        for x, y in zip(t, top, strict=True)
                    )
                )
                group = []
                for p, r, m in parts:
                    for high, w in cut(p, line):
                        if high and j < 18 and r == 4:
                            continue
                        group.append(
                            (
                                w,
                                r + int(high and j < 18),
                                m | (1 << labels[j - 18] if high and j >= 18 else 0),
                            )
                        )
                parts = group
        for p, r, m in parts:
            assert r == 4
            for _, u in cut(p, A[23]):
                for _, v in cut(u, A[35]):
                    yield m, v, top


def mapto(w, t):
    _, A, _ = bank()
    return tuple(Q(abs(dot(A[i], w)), dot(t, w)) for i in [23, 35])


def region(q, plan):
    _K, A, B = bank()
    paid = sum(1 << j for j in plan if j not in {23, 35})
    cells = []
    for m, P, t in polygon(q):
        if (m & paid).bit_count() > 2:
            continue
        # The same control bank suffices on every necessary open piece?
        # Retain this as a test even if a different weak bank must be used.
        z = next(
            (
                j
                for j, S in enumerate(B)
                if all(abs(dot(A[i], w)) <= q * dot(t, w) for w in P for i in unpack(S))
            ),
            None,
        )
        cells.append((m, P, t, z))

    def data(full):
        sole = []
        other = []
        for m, P, t, z in cells:
            if full and z is None:
                continue
            k = m.bit_count() if full else (m & paid).bit_count()
            if k < 2:
                sole.extend(mapto(w, t)[0] for w in P)
            if k == 2:
                other.append([mapto(w, t) for w in P])
        xmax = min(sole)
        # Exact projection when a common worst corner exists. Otherwise
        # keep each southwest-facing edge for interpolation.
        return xmax, other

    return cells, data(False), data(True)


def run(times, inputs):
    hist = past(57, "calibrations_fox")
    plan = hist["plan"]
    a, b = map(Q, hist["gains"])
    q, w, strong, loss = contact(a, b)
    M = {m for _, m, _ in open_cells(q, a, b)}
    assert all(len(set(unpack(m)) & set(plan)) >= 3 for m in M)
    u = Q(hist["threshold"])
    cells, allowed, necessary = region(u, plan)
    _K, A, B = bank()
    for m, P, t, z in cells:
        assert z == 0
        assert all(
            any(abs(dot(A[i], w)) < u * dot(t, w) for w in P) for i in unpack(B[z])
        )
    caps = [
        min(
            Q(dot(top, w), abs(dot(A[i], w)))
            for _, _, top, P in tops()
            for w in P
            if dot(A[i], w)
        )
        for i in (23, 35)
    ]

    def compact(z):
        f, V = z
        x, y = min(v for p in V for v in p)
        r, s = min((v for p in V for v in p), key=lambda v: v[1])
        assert x < f < u < r and s < y
        assert any((x, y) in p and (r, s) in p for p in V)
        # Exposed lower supporting line for the entire paid and
        # universal point sets, with its segment realized in one cell.
        assert all((v - y) * (r - x) >= (s - y) * (t - x) for p in V for t, v in p)
        return [u / f, u / x, x, y, r, s, u / (y + (s - y) * (f - x) / (r - x))]

    edge = compact(allowed)
    assert edge == compact(necessary)
    assert caps[0] >= edge[1] and caps[1] >= edge[-1]
    return {
        "price": str(q),
        "point": list(map(str, w)),
        "mandatory": strong,
        "loss": loss,
        "masks": [unpack(m) for m in sorted(M)],
        "cells": [[unpack(m), z] for m, p, t, z in cells],
        "boundary": list(map(str, edge)),
        "caps": list(map(str, caps)),
    }

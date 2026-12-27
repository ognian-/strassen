"""Two exceptional calibration scales in the 134-job clock problem."""

from functools import cache
from itertools import pairwise, product
from math import prod

from gmpy2 import mpq as Q

from ..fiftyfour._clockopt import EPS
from ..fiftyfour._drift import (
    DEN,
    E0,
    E1,
    EARLY,
    LATE,
    LB,
    UB,
    J,
    L,
    R,
    coeff,
    controls,
    cuts,
    jobs,
    old,
    screen,
)
from ..fiftyfour._parametric import Dual
from ..fiftyfour._private import normalized, q
from ..fiftythree._bounds import D, band

LOW = Q(".481")
H = Q(".0381")
CUT = Q(".0372")
MID = Q(".277")
MAX = Q(".293")
FAM = (58, 62, 74, 78, 90, 93, 102, 105)
AUX = (40, 45, 50, 54)


def budget(h, u, loss8, j=18):
    U = jobs()[j]
    A = []
    B = []
    for i, (x, y, z) in enumerate(U):
        B.append(x + h * y)
        A.append(B[-1] + u * h * z * (1 - EPS * int(i == 8 and loss8)))
    return (A[8] * B[1] / B[9] - A[20]) / (-u * h * U[20][2])


def origin(h, loss9, j=58):
    (x, y, z), (a, b, c) = jobs()[j][20], jobs()[j][9]
    return 1 - c * (1 + EPS * int(loss9)) * (x + h * y) / (z * (a + h * b))


def necessary():
    boxes = [(Q(0), Q(1))]
    for j, x, _ in old("clocks")["reject"][:-1] + [[13, str(H), 0]]:
        assert Q(x) <= H
        C = screen(jobs()[j], Q(x))
        boxes = [
            (max(u, a), min(v, b))
            for u, v in boxes
            for a, b in C
            if max(u, a) < min(v, b)
        ]
    assert len(boxes) == 1 and LOW < boxes[0][0] < boxes[0][1] < R
    return list(map(str, boxes[0]))


def signed(U, s, last):
    d = 10**8 * DEN
    P = [[], [], []]
    for i, (x, y, z) in enumerate(U):
        amount = 1 if i < 20 else int(s * DEN)
        a, b = LB * (DEN - amount), UB * (DEN + amount)
        for t in (-1, 1):
            for j, h in enumerate(
                (max(a * t * z, b * t * z), min(a * t * z, b * t * z), 0)
            ):
                P[j].append((t * x * d, t * y * d + h, (i, t)))
    data = [cuts(t, i, last) for t, i in ((P[0], 5), (P[1], 1), (P[2], 5), (P[2], 1))]
    E = sorted(set.union(*(a for a, r in data)) | {x for x in (E0, E1, H) if x <= last})
    bad = []
    for a, b in pairwise(E):
        t = (a + b) / 2
        u, v, w, z = (win(t) for e, win in data)
        assert v[0] + a * v[1] > 0 and v[0] + b * v[1] > 0
        acc = controls(coeff(u, v, w, z), a, b)
        assert a or acc[0] == 0
        if a and acc[0] >= 0 or acc[1] >= 0 or acc[2] >= 0:
            bad.append((a, b, u[2], v[2], w[2], z[2]))
    return len(E) - 1, bad


def guard(j, early=False):
    U = jobs()[j]
    # Interval corners, with independent signed row bounds.
    event = j in FAM + AUX
    for h, u in product(
        (Q(0), J) if event else ((E0, E1) if early else (H, J)),
        (Q(0), Q(1)) if event else ((L, R) if early else (LOW, R)),
    ):
        B = [x + h * y for x, y, z in U]
        A = [B[i] + h * u * z for i, (x, y, z) in enumerate(U)]
        E = [
            abs(h * u * z)
            * ((MID if not (event or early) else MAX) if i >= 20 else EPS)
            for i, (x, y, z) in enumerate(U)
        ]

        if event:
            assert U[20] == jobs()[58 if j in FAM else 40][20]
            assert U[9] == jobs()[58 if j in FAM else 40][9]
            assert U[9][2] > 0 and U[20][2] > 0
            assert -A[9] - E[9] > max(abs(A[i]) + E[i] for i in range(22) if i != 9)
            assert all(-A[i] - E[i] > -A[20] + E[20] for i in (10, 12, 1))
            assert -A[20] - E[20] > abs(A[21]) + E[21]
            assert all(
                -B[20] >= abs(B[i]) for i in range(22) if i not in (1, 9, 10, 12)
            )
            assert max(abs(B[i]) for i in (1, 10, 12)) < -B[9]
            assert min(-B[i] for i in (1, 10, 12)) > -B[20]
        elif early:
            assert all(
                -A[i] - E[i] > abs(A[b]) + E[b] for b in (20, 21) for i in (9, 10)
            )
        else:
            assert B[9] > max(abs(B[i]) for i in range(22) if i != 9)
            assert B[1] > max(
                abs(B[i]) for i in range(22) if i not in (1, 8, 9, 11, 12)
            )
            assert min(-B[8], -B[11], B[12]) > B[1]
            assert A[8] - E[8] > max(abs(A[i]) + E[i] for i in range(22) if i != 8)
            assert A[12] - E[12] > abs(A[21]) + E[21]
            assert U[8][2] > 0 and U[20][2] < 0
            if j in (6, 10, 18, 22):
                assert min(A[0] - E[0], -A[11] - E[11], -A[10] - E[10]) > max(
                    A[20] + E[20], A[12] + E[12]
                )
                assert -A[20] + E[20] < A[12] - E[12]
            else:
                assert abs(A[20]) + E[20] < A[12] - E[12]


@cache
def norm(j):
    return normalized(j)


def gradient(j, u, h):
    U = norm(j)

    def row(i):
        x, y, z = U[i]
        return h * (u * z * (1 + band(-q(EPS), q(EPS)) if i == 8 else 1) + y) + x

    def fixed(i):
        x, y, _z = U[i]
        return h * y + x

    return (row(8) * fixed(1) / fixed(9) - row(20)) / (u * h * (-U[20][2]))


def proof():
    guards = {}
    for s, last in ((MID, J), (MAX, CUT)):
        counts = []
        active = {}
        for i, U in enumerate(jobs()):
            n, t = signed(U, s, last)
            counts.append(n)
            for a, b, *keys in t:
                if i in FAM + AUX:
                    assert keys == [(20, -1), (9, -1), (20, -1), (9, -1)]
                elif E0 <= a < b <= E1:
                    assert i in EARLY
                else:
                    assert H <= a < b and i in EARLY + LATE
                active.setdefault(i, []).append(keys)
        guards[str(s)] = {
            "cells": sum(counts),
            "active": [[i, z] for i, z in active.items()],
        }
    for j in EARLY:
        guard(j, True)
    for j in EARLY + LATE + FAM + AUX:
        guard(j)
    for u in (L, R):
        assert budget(H, u, True) > MID
    for j in (58, 40):
        assert origin(Q(0), True, j) > origin(J, False, j)
    x, y, z = jobs()[58][20]
    a, b, c = jobs()[58][9]
    assert a < 0 and b < 0 and 0 < c * (y * a - x * b) * (1 + EPS) < z * a * a
    assert origin(Q(0), False) < MAX and origin(CUT, False) < MID

    # S40 - S58 has fixed sign by the three quadratic controls.
    def g(h):
        return (origin(h, True, 40) - origin(h, False, 58)) * prod(
            jobs()[j][9][0] + h * jobs()[j][9][1] for j in (40, 58)
        )

    assert min(g(Q(0)), g(J), 4 * g(J / 2) - g(Q(0)) - g(J)) > 0
    gaps = []
    for i in range(32):
        h = Dual(band(*(q(H + (J - H) * t / 32) for t in (i, i + 1))), 0, 1)
        u = Dual(band(q(LOW), q(R)), 1)
        a, b = [gradient(j, u, h) for j in (18, 6)]
        assert a.n.l > 0 and b.n.l > 0 and a.w.h < -10 * D and b.w.h < -10 * D
        small = Dual(band(q(L), q(R)), 1)
        gap = gradient(6, small, h).a.l - gradient(18, small, h).a.h
        assert gap > 0
        gaps.append(int(gap * 10**12 // D))
    return {"guard": guards, "gap": min(gaps), "necessary": necessary()}

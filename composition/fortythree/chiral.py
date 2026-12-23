"""Adaptive comparison of a binary rectangle and unrestricted paired symbols."""

from functools import cache
from fractions import Fraction
from itertools import product


def envelope(pieces, op):
    # Consecutive affine pieces (start, intercept, slope), for p >= 0.
    cuts = sorted(set(x for curve in pieces for x, _, _ in curve))
    result = []
    for i, x in enumerate(cuts):
        lines = {max(t for t in curve if t[0] <= x)[1:] for curve in pieces}
        points = {x}
        for a, b in lines:
            for c, d in lines:
                if b == d:
                    continue
                q = Fraction(a - c, d - b)
                if x < q and (i + 1 == len(cuts) or q < cuts[i + 1]):
                    points.add(q)
        for t in sorted(points):
            _, b, a = op((a + t * b, b, a) for a, b in lines)
            if not result or (a, b) != result[-1][1:]:
                result.append((t, a, b))
    return tuple(result)


def solve(anonymous, fee, row=0, column=0, order=4):
    @cache
    def value(B, f):
        R, C = len(B), len(B[0])
        active = [(i, j) for i in range(R) for j in range(C) if B[i][j] >= 0]
        if len(active) == 1 and (
            not anonymous or active[0][0] < R - 1 and active[0][1] < C - 1
        ):
            return ((0, 0, 0),)
        offers = []
        for a, b in ((9, 0), (8, 0), (0, 1)):
            replies = []
            for x, y in set(
                (i if a != 8 else -1, j if a != 9 else -1) for i, j in active
            ):
                # If a response uses a fresh symbol, retain the old
                # anonymous remainder as a distinct copy after it.
                U = R + int(anonymous and x == R - 1)
                V = C + int(anonymous and y == C - 1)
                H = tuple(
                    tuple(
                        max(
                            -1,
                            B[min(i, R - 1)][min(j, C - 1)]
                            - int((x >= 0 and x != i) or (y >= 0 and y != j)),
                        )
                        for j in range(V)
                    )
                    for i in range(U)
                )
                if H == B:
                    break
                replies.append(value(H, f))
            else:
                if f:
                    replies.append(
                        tuple(
                            (
                                p,
                                u
                                + (
                                    (fee if a == 0 else row if a == 9 else column)
                                    if f == 2
                                    else 0
                                ),
                                v,
                            )
                            for p, u, v in value(B, f - 1)
                        )
                    )
                worst = envelope(replies, max)
                offers.append(tuple((p, u + a, v + b) for p, u, v in worst))
        return envelope(offers, min)

    rows = []
    for e, f in product(range(1, order + 1), range(3)):
        N = 1 if anonymous else 2
        curve = value(((e,) * N,) * N, f)
        rows.append([e, f, [[str(p), a, b] for p, a, b in curve]])
    return rows, value.cache_info().currsize


def run(times, inputs):
    rows = []
    for fee in (1, 4, 9, 17):
        low, n = solve(False, fee)
        high, m = solve(True, fee)
        rows.append([fee, n, m, low, high])
    return rows

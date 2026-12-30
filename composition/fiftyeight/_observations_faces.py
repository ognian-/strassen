"""Recurrent service with two outward moves and a single return move."""

from fractions import Fraction as Q
from functools import cache

from ..fiftysix.reserved import dominates, prune, trips


@cache
def frontier(req, S, kind, mode):
    tasks = trips(S, kind, 2, 1)

    def mask(x):
        return sum(1 << j for j in set(x))

    def charge(x, y, U):
        if mode == "job":
            return sum(a != b == 4 for a, b in zip(x, y, strict=True))
        if mode == "once":
            return int(4 in y and not U & 16)
        raise ValueError(mode)

    def price(x, U):
        return (
            1 + 2 * bool(U & 4) + 3 * bool(U & 8),
            0,
            sum(a != b for a, b in zip(x, (2, 3, req), strict=True)),
        )

    def add(row, b):
        x, y, z = row
        return x, y + b, z

    def settle(M, X):
        if any(dominates(Y, X) for Y in M):
            return
        M[:] = [Y for Y in M if not dominates(X, Y)]
        M.append(X)

    @cache
    def get(x, U, k):
        current = price(x, U)
        if not k:
            return [(current,)]
        A = []
        for r, t, z in tasks[x]:
            new = U | mask(t)
            p = charge(x, t, U) + charge(t, z, new)
            alt = add(price(r, U | mask(r)), charge(x, r, U))
            for rec in get(z, new | mask(z), k - 1):
                settle(A, prune(current, alt, *(add(i, p) for i in rec)))
        return A

    def stage(k):
        C = []
        for x in tasks:
            for rec in get(x, mask(x), k):
                settle(C, prune(*(add(i, int(4 in x)) for i in rec)))
        return tuple(sorted(C))

    return stage


def intervals(F, k, f, D):
    spans = []
    for policy in F:
        lo, hi = Q(0), None
        for a, b, c in policy:
            for r, d in ((1, D), (k + 1, 0)):
                gap = 5 + f + d - a - c * f
                if b < r:
                    lo = max(lo, gap / (b - r))
                elif b > r:
                    q = gap / (b - r)
                    hi = q if hi is None else min(hi, q)
                elif gap <= 0:
                    hi = 0
        if hi is None or lo < hi:
            spans.append((lo, hi))
    out = []
    for a, b in sorted(spans, key=lambda p: p[0]):
        if not out or out[-1][1] is not None and a >= out[-1][1]:
            out.append([a, b])
        else:
            c = out[-1][1]
            out[-1][1] = None if b is None or c is None else max(b, c)
    return [[str(a), str(b)] for a, b in out]


def run():
    data = []
    for req, S in ((2, (0, 1)), (3, (1, 2))):
        for kind in ("busy", "first"):
            get = frontier(req, S, kind, "job")
            for k in (1, 2, 3, 4, 5, 6):
                F = get(k)
                data.append(
                    [
                        req,
                        kind,
                        k,
                        F,
                        [
                            intervals(F, v, Q(14, 13), D)
                            for v, D in ((2, Q(80, 39)), (k, Q(80, 39)), (k, Q(0)))
                        ],
                    ]
                )
    return data

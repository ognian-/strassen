"""Finite cylinders for the two guarded ends at the ordinary radial seam."""

from fractions import Fraction as Q
from itertools import pairwise

from ..fiftyeight._observations_guards import words
from ..sixty.observations_radial import actual, follow, hull, intervals, lower, past
from .observations import emit


def prepend(n, den):
    for d in range(-2, 3):
        q = 2 * (n - den * d)
        if abs(q) < 3 * den:
            yield q, d


def cuts(f):
    level = {0: ()}
    den = 1
    for _ in range(f - 1):
        fresh = {}
        for i, s in level.items():
            for j, d in prepend(i, den):
                if d & 1 and (not s or s[0] & 1):
                    continue
                assert j not in fresh
                fresh[j] = (d,) + s
        level = fresh
        den *= 3
    return level, den


def probes(old, level, den):
    out = []
    for r, sign in zip(old, (1, -1), strict=True):
        h = r["read"]
        w = r["other"]
        ((L, R),) = intervals(h)
        ((A, B),) = intervals(w)
        p, q = (L, A) if sign == 1 else (B, R)
        assert p < q and h[-1] == w[-1] == 0
        data = sorted(i for i in level if i % 8 == 0 and p * den < i < q * den)
        if not data:
            out.append(None)
            continue
        i = data[len(data) // 2]
        D = list(level[i]) + [sign]
        u = lower(D)
        assert u[0] == 0 and all(not (a & b & 1) for a, b in pairwise(u))
        assert hull(D)[int(sign == 1)] == Q(i, den)
        assert intervals(h + u[1:]) and not intervals(w + u[1:])
        v = r["d"][: len(h) - 1] + D
        lo, hi = hull(v)
        truth = actual(h + u[1:], v, (lo + hi) / 2)
        out.append(
            {
                "read": h,
                "other": w,
                "suffix": u[1:],
                "bound": str(Q(i, den)),
                "truth": truth,
                "d": v,
                "opportunities": len(data),
            }
        )
    return out


def run():
    old = past(60, "observations_radial")["positions"]
    rows = []
    best = None
    for f in range(3, 14):
        T, d = cuts(f)
        count = sum(i % 8 == 0 for i in T)
        assert all(i % 2 == 0 for i in T)
        rows.append([f, 3 ** (f - 1), len(T), count])
        if not best:
            z = probes(old, T, d)
            if all(z):
                best = [f, z]
    assert best
    A = words(4, 2)
    B = words(4, 2, guard=True)
    for h, v in A.items():
        valid = sum(
            1 << j for j in range(16) if not (h[-1] & (j >> 2) & 1 or j & (j >> 2) & 1)
        )
        assert B[h] == v & valid
    follow.cache_clear()
    return {
        "counts": rows,
        "first": best,
        "parity": [
            len(set(A.values())),
            len(set(B.values())),
            len(set(zip(A.values(), B.values(), strict=True))),
        ],
    }


if __name__ == "__main__":
    emit(run)

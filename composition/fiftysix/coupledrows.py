"""Exact and truncated support tests on the five established leading indices."""

from itertools import accumulate
from math import comb

from . import _countplanes as native
from . import momentfaces as geometry


def support(X):
    top = []
    for part in (X[1::2], X[::2]):
        d = len(part)
        vals = sorted(part * 2, reverse=True)
        s = list(accumulate(vals, initial=-sum(part)))
        top.append((s, d))
    return top


def keep(value, s, x, y, eps):
    (even, a), (odd, b) = s
    return (
        value <= even[a + x] + odd[b + y] + eps
        and -value <= even[a - x] + odd[b - y] + eps
    )


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def assess(i, H):
    shifts, *planes = native.vectors(i)
    V = [v[3::-1] for v in geometry.V[1 : i + 1]]
    cuts = [v[3::-1] for v, w in H]
    sizes = []
    # Project both the unrounded and rounded original operands on exactly
    # the normalized integer directions used in the native computation.
    for scale, counts in ((True, False), (True, True), (False, False), (False, True)):

        def project(u, scale=scale):
            return tuple(
                x >> s if scale else x << (max(shifts) - s)
                for x, s in zip(u, shifts, strict=True)
            )

        W = list(map(project, V))
        U = list(map(project, cuts))
        accepted = set(range(len(H)))
        stages = []
        for c in planes:
            z = [dot(v, c) for v in W]
            radius = sum(map(abs, z))
            eps = (i + 1) * sum(map(abs, c)) if scale else 0
            bounds = support(z)
            for k in tuple(accepted):
                x, y = H[k][0][-2:]
                v = dot(U[k], c)
                if counts:
                    ok = keep(v, bounds, x, y, eps)
                else:
                    ok = abs(v) <= radius + eps
                if not ok:
                    accepted.remove(k)
            stages.append(len(accepted))
        sizes.append(stages)
    return sizes


def exact_normals(i, H):
    # Shift five-column stencils over the endpoint. Include an even/odd pair
    # of very small positions, then choose the three moment anchors.
    live = set(range(len(H)))
    first = None
    sizes = []
    for u, v in ((1, 2), (31, 88), (52, 101), (78, 131), (90, 147), (127, 142)):
        for t in ((1, 7, 30), (0, 4, 19), (2, 12, 39)):
            J = [u, v, *(i - x for x in t)]
            h = geometry.minors(J)
            Z = sum(abs(dot(w, h)) for w in geometry.V[1 : i + 1])
            for k in tuple(live):
                x = abs(dot(H[k][0], h))
                if x > Z:
                    if first is None:
                        first = [H[k][1], J, x, Z]
                    live.remove(k)
            sizes.append(len(live))
    return sizes, first


def widths():
    high = [comb(native.STOP + 1, j + 1).bit_length() for j in native.ROWS]
    assert all(a <= b for a, b in zip(high, (254, 126, 62, 62), strict=True))
    for i in range(89, native.STOP + 1):
        shifts, *planes = native.vectors(i)
        assert len(planes) == 17
        assert all(abs(v) <= 1 << 20 for c in planes for v in c)
        assert all(
            comb(i + 1, j + 1) < 1 << (25 + s)
            for j, s in zip(native.ROWS, shifts, strict=True)
        )
    return high


def run(times, inputs):
    result = []
    for m in range(220, 225):
        i = m - 15
        H = geometry.visit(m, 14)
        sizes = assess(i, H)
        exact = exact_normals(i, H)
        result.append([m, len(H), sizes, exact])
    return {"high": widths(), "rows": result}

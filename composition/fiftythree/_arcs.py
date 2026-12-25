"""Admissible arc bins for triangles in the whole circular segment."""

from fractions import Fraction as Q
from math import isqrt


def cover(vertices, n=256):
    scale = 10**30
    B = []
    for a, b in vertices:
        L = []
        for t in (a, b):
            g = (2 * t + 1) * scale**2 // (2 * (2 + a + b))
            h = isqrt(g)
            L.extend((h, h + 1))
        B.append(L)
    N = 2 * n
    pts = [
        (n * n - i * i, 2 * i * n, n * n + i * i)
        if i < n
        else ((i - n) * n, (2 * n - i) * n, n * n)
        for i in range(N)
    ]

    def ok(i, j):
        # A chord cutting off a subarc of every admissible forward arc.
        if j <= i + 1:
            return True
        x, y, h = pts[(i + 1) % N]
        a, b, d = pts[j % N]
        X, Y = y * d - b * h, a * h - x * d
        C = (x * b - y * a) * scale
        return all(
            C + X * (L if X < 0 else R) + Y * (l if Y < 0 else r) >= 0
            for L, R, l, r in B
        )

    left = [0] * N
    right = [0] * N
    wraps = []
    for i in range(N):
        for j in range(i, N):
            if ok(i, j):
                left[i] |= 1 << j
                right[j] |= 1 << i
            if ok(j, i + N):
                wraps.append((i, j))
    triples = []
    for i, k in wraps:
        H = left[i] & right[k]
        while H:
            j = (H & -H).bit_length() - 1
            H &= H - 1
            triples.append((i, j, k))
    assert triples and all(i < j < k < n for i, j, k in triples)
    bounds = [(min(r), max(r) + 1) for r in zip(*triples, strict=True)]
    return {
        "n": n,
        "points": [[str(a), str(b)] for a, b in vertices],
        "admissible": sum(k.bit_count() for k in left),
        "wraps": len(wraps),
        "triples": triples,
        "bounds": bounds,
    }


def locate(m, n, d):
    w = Q(d, 1000)
    y = Q({16: 218, 18: 221, 19: 223}[m], 10) if n == 15 else n
    assert n <= y <= n + w
    P = [
        (m + n + 2 * w, 0) if n == 15 else (m + w, 0),
        (m + n + w, n),
        (m + w, y),
        (m, n + w),
    ]
    return cover(P)

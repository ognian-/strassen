"""Extending all selected binary frames to a common modulus with fixed support."""

from .common import get
from .lifts import lift, mul, rank3


def inverse(A, m):
    n = len(A)
    eye = [[int(i == j) for j in range(n)] for i in range(n)]
    b = [r + q for r, q in zip(A, eye)]
    det = 1
    for i in range(n):
        # The input is the identity modulo two. Adding twice another row
        # preserves that property while obtaining a ternary pivot.
        assert b[i][i] % 2
        if not b[i][i] % 3:
            j=next(j for j in range(i+1,n) if b[j][i]%3)
            b[i]=[(x+2*y)%m for x,y in zip(b[i],b[j])]
        t = b[i][i]
        det = (det * t) % m
        b[i] = [x * pow(t, -1, m) % m for x in b[i]]
        for k, r in enumerate(b):
            if k != i:
                b[k] = [(x - r[i] * y) % m for x, y in zip(r, b[i])]
    g = [v[n:] for v in b]
    assert mul(A, g, m) == mul(g, A, m) == eye
    return det, g


def repair(P, B):
    a = [[(u & v).bit_count() for v in B] for u in P]
    r = rank3(a)
    charges = []
    steps = 0
    used = []

    def visit(a, r):
        nonlocal steps
        if r == 17:
            return a
        for j, col in enumerate(B):
            if j in used:
                continue
            for i in range(64):
                if not col >> i & 1:
                    continue
                z = [row.copy() for row in a]
                for h, u in enumerate(P):
                    z[h][j] += 256 * (u >> i & 1)
                steps += 1
                if rank3(z) != r + 1:
                    continue
                charges.append((j, i))
                used.append(j)
                ans = visit(z, r + 1)
                if ans:
                    return ans
                used.pop()
                charges.pop()
        return None

    b = visit(a, r)
    assert b and len(charges) == 17 - r
    det, g = inverse(b, 256 * 81)
    assert [[v % 256 for v in row] for row in g] == lift(a)[0]
    return [r, charges, steps, det]


def run(times, inputs):
    result = {}
    for k, rows in get("lifts")["cuts"].items():
        out = []
        for t in rows:
            d = t["best"]
            if d:
                out.append([repair(d["projection"], B) for B in d["frames"]])
        result[k] = out
    return result

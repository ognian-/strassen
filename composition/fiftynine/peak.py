"""Peak coefficient versus the final multiplier on the redundant polarization bank."""

import json
from itertools import combinations
from math import gcd, prod

from ..fiftyeight.exterior import multiply, sub
from ._installed import N, O, base, combine, target, twice
from .slopes import bezout

REQUIRES = ("slopes",)


def center(a, d):
    return (a + d // 2) % d - d // 2 if d else a


def small(b, A):
    if not b:
        assert not A
        return [([], 0)]
    for j in range(1, len(b) + 1):
        choices = []
        for S in combinations(range(len(b)), j):
            h, c = bezout([b[i] for i in S])
            if A % h:
                continue
            v = [0] * len(b)
            for i, t in zip(S, c, strict=True):
                v[i] = t * (A // h)
            i = S[0]
            for t in S[1:]:
                q = b[i] // gcd(b[t], b[i])
                y = center(v[t], q)
                v[i] += (v[t] - y) * b[t] // b[i]
                v[t] = y
            assert sum(x * y for x, y in zip(b, v, strict=True)) == A
            choices.append((v, j))
        if choices:
            return choices
    raise ValueError((b, A))


def data(a, M, t):
    P = prod(a)
    G = M // P
    m = G * t
    H = P // 6
    p = [P // x for x in a]
    r = [center(-t * pow(y, -1, x), x) for y, x in zip(p, a, strict=True)]
    u = (-t - sum(x * y for x, y in zip(p, r, strict=True))) // P
    b = [(x - 2) * (x - 3) for x in a[2:]]
    d = [x * (P // 6 // v) for x, v in zip(b, a[2:], strict=True)]
    L = G**2 * P * gcd(*d)
    h = m - sum(r)

    def load(K):
        Z = [
            3 * u - h + sum((x - 3) * k for x, k in zip(a[2:], K, strict=True)),
            h - 2 * u + sum((2 - x) * k for x, k in zip(a[2:], K, strict=True)),
        ] + K
        z = [x + y * w for x, y, w in zip(r, a, Z, strict=True)]
        assert sum(z) == m and sum(x * y for x, y in zip(z, p, strict=True)) == -t
        return z, -m + G**2 * sum(x * y**2 for x, y in zip(z, p, strict=True))

    zz, c = load([0] * len(b))

    def fit(C):
        if not b:
            assert C == c
            return zz, 0
        B = (C - c) // (G**2 * P)
        K = [center(B * pow(x, -1, v), v) for x, v in zip(d, a[2:], strict=True)]
        X = (B - sum(x * w for x, w in zip(K, d, strict=True))) // H
        solutions = []
        for coeff, j in small(b, X):
            w = [k + t * x for k, t, x in zip(K, coeff, a[2:], strict=True)]
            z, y = load(w)
            assert y == C
            solutions.append((z, j))
        return min(solutions, key=lambda t: max(map(abs, t[0])))

    return m, L, c, fit


def lower(m, L, c, s):
    return max(2 * m, abs(center(c, L)), abs(center(s * c + 2 * m, L)))


def peak(a, M, t, s):
    m, L, c, fit = data(a, M, t)
    h = lower(m, L, c, s)
    vals = [center(c, L), s * (center(s * c + 2 * m, L) - 2 * m)]
    z = [fit(v) for v in vals]
    assert all(max(map(abs, q)) <= h for q, j in z)
    Q = [multiply(*combine(N[0], O[13], 1 + M // u, s * (1 + M // u))) for u in a]
    limit = 0
    for v, y in zip(twice(), target, strict=True):
        row = {i: m * x for i, x in enumerate(v) if i != 49 and x}
        residual = {i: 2 * m * x for i, x in y.items()}
        if v[49]:
            assert v[49] == -1 and v[13] in (0, 2)
            j = v[13] // 2
            row[13] = row.get(13, 0) + s * vals[j]
            for x, l in zip(Q, z[j][0], strict=True):
                sub(residual, x, -l)
            limit = max(limit, *map(abs, z[j][0]))
        for i, k in row.items():
            limit = max(limit, abs(k))
            sub(residual, base[i], k)
        assert not residual
    assert limit == h
    return {"scale": 2 * m, "step": L, "residues": vals, "lifts": z, "peak": h}


def run(times, inputs):
    w = json.loads((inputs / "slopes.json").read_text())["weights"]
    M = prod(w)
    assert (
        max(abs(u) for r in twice() for j, u in enumerate(r) if j not in (49, 13)) == 2
    )
    table = []
    for mask in range(128):
        a = w[:2] + [q for j, q in enumerate(w[2:]) if mask >> j & 1]
        table.append([peak(a, M, 1, s) for s in (1, -1)])
    ans = []
    for s in (1, -1):
        m, L, c, _ = data(w, M, 1)
        assert m == 1
        t = 1
        bill = abs(c) + 99
        rows = []
        while 2 * t < bill:
            h = lower(t, L, t * c, s)
            if h < bill:
                z = peak(w, M, t, s)
                assert z["peak"] == h
                rows.append(z)
                bill = h
            t += 1
        ans.append({"orientation": s, "frontier": rows, "stop": t})
    return {"retained": table, "tariffs": ans}

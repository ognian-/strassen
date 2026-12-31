"""Fresh products and sharp costs at the two Coxeter interior probes."""

import argparse
import json
from fractions import Fraction as Q
from functools import cache
from math import ceil
from pathlib import Path

from ..fiftynine.gocstep import (
    E,
    F,
    I,
    J,
    V,
    apply,
    basis,
    chart,
    gallery,
    mm,
    purchase,
    response,
    solve,
)
from .calibrations_localmetric import bound, pack

gallery = cache(gallery)

TINY = Q(11, 10000)
LARGE = Q(31, 10000)


def dot(a, b):
    return sum(u * v for u, v in zip(a, b, strict=True))


def add(a, c, b):
    return tuple(x + c * y for x, y in zip(a, b, strict=True))


def mix(x, V):
    return tuple(dot(x, w) for w in zip(*V, strict=True))


def normals(A):
    B, _ = basis(A)
    out = []
    for i in range(16):
        if i in B:
            continue
        v = [int(j == i) for j in range(16)]
        for j in sorted(B, reverse=True):
            v[j] = -dot(v, B[j])
        assert all(not dot(w, v) for w in A)
        out.append(tuple(v))
    return out


def testing(m, t, sign):
    S, _ = gallery(m)
    x = S[1]
    D = (x, -2, 2, -x)
    a = E
    W = []
    for i in range(2 * m):
        if m == 5 or (sign == 0 and i % 2 == 0) or (sign and i % 4 == 0):
            W.extend(response(add(D, t * (sign or 1), a)))
        a = mm(mm(S, E), a)
    return response(I) + W


def small(m, sign):
    c = gallery(m)[0][1] / 2
    D = (2 * c, -2, 2, -2 * c)
    C = add(add(I, 1, D), sign * TINY / 5, E)
    A = purchase(I, I) + [chart(C, C)[j] for j in (0, 1, 2, 5)]
    if not sign:
        return A + [apply(V[0], (-c, 0, 1, 0)), apply(V[2], (0, -c, 0, 1))]
    return A + [apply(E, (2, 1, 1, 2))]


SEED = (
    526168050,
    -3604571,
    -5494149,
    526387633,
    526784263,
    -3382533,
    56157886,
    148377221,
    146784318,
    59863569,
    27999153,
    63551787,
    368318,
    -35288634,
    35260528,
    -226420,
    62873133,
    29802839,
)


def plane(m, sign):
    c = gallery(m)[0][1] / 2
    if not sign:
        h = Q(9, 10)
        nums = [([0, -h * (1 - c), h * (1 - c), 0], [1, h, h, 1], [c, h * c, h * c, c])]
    else:
        nums = []
        for j in range(2):
            par = [Q(v, 10**9) for v in SEED[j::2]]
            b = par[:3] + [par[0] + par[1] - par[2]]
            w = [LARGE * z / 2 + c * u for z, u in zip(par[5:], b, strict=True)]
            nums.append(([par[3], w[1] - b[1], b[2] - w[2], par[4]], b, w))
    out = []
    for a, b, w in nums:
        y = (0,) * 16
        for k in range(4):
            y = add(y, 1, response(mix((a[k], b[k], w[k]), (E, F, J)))[k])
        if sign == -1:
            y = y[::-1]
        assert all(not dot(y, u) for u in purchase(I, I))
        out.append(y)
    return out


def check(m, t, sign, A):
    N = normals(A)
    assert len(N) == 16 - len(A)
    W = testing(m, t, sign)
    coeff = solve(A + N, W)
    gains = []
    errors = []
    for v, z in zip(coeff, W, strict=True):
        assert mix(v, A + N) == z
        P = v[: len(A)]
        R = mix(v[len(A) :], N)
        gains.append(ceil(sum(bound(a, m) for a in P)))
        errors.append(ceil(sum(bound(a, m) ** 2 for a in R) * 10**12))
    return max(gains), max(errors)


def annihilate(x, N, J):
    M = [[dot(apply(x, V[j]), n) for j in J] for n in N]
    if len(M) == 1:
        a, b = M[0]
        u = (b, -a)
    else:
        (a, b, c), (d, e, f) = M
        u = (b * f - c * e, c * d - a * f, a * e - d * b)
    y = [0] * 4
    for j, w in zip(J, u, strict=True):
        y[j] = w
    return tuple(y)


LINES = [
    ((1, 1, 1, 1), (1, 2), 1),
    ((1, -1, 1, -1), (0, 1), 1),
    ((1, -1, 1, 1), (2, 3), 2),
    ((1, 1, 1, -1), (0, 1), 0),
    ((1, -1, -1, -1), (2, 3), 3),
    ((1, 1, -1, 1), (0, 2), 0),
    ((1, -1, 1, 1), (1, 3), 3),
    ((1, -1, -1, -1), (0, 2), 0),
]
DOUBLE = [
    ((1, -1, -1, 1), (0, 1, 2), 2),
    ((1, -1, -1, 1), (0, 1, 3), 1),
    ((1, -1, -1, -1), (1, 2, 3), 1),
    ((1, 1, 1, -1), (0, 1, 2), 2),
    ((1, -1, -1, -1), (0, 2, 3), 0),
    ((1, 1, -1, 1), (0, 1, 3), 1),
    ((1, -1, 1, 1), (0, 1, 2), 2),
]


def large(m, sign):
    N = plane(m, sign)
    A = purchase(I, I)[:]
    for x, cols, j in DOUBLE if sign else LINES:
        if sign == -1:
            x = x[::-1]
            cols = tuple(3 - k for k in cols)
            j = 3 - j
        y = annihilate(x, N, cols)
        v = apply(x, tuple(v / y[j] for v in y))
        assert not any(dot(v, n) for n in N)
        A.append(v)
    return A


def run():
    data = []
    for m, s in [(5, 0), (6, 0), (6, 1), (6, -1)]:
        for t, A in [(TINY, small(m, s)), (LARGE, large(m, s))]:
            gains, errors = check(m, t, s, A)
            assert gains <= 100 and errors <= 10**6
            data.append(
                [
                    m,
                    s,
                    str(t),
                    len(A),
                    gains,
                    errors,
                    [[pack(z) for z in v] for v in A[7:]],
                ]
            )
    return data


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")

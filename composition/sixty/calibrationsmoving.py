"""Integral branches for the eight moving supports with two or more extra classes."""

import argparse
import json
from itertools import count, product
from math import gcd, prod
from pathlib import Path

from ..fortyseven.common import past
from .calibrationsembeddings import mul

T = (0, 1)
TI = (-1, 1)
TAU = (-1, 2)
ONE = (1, 0)
LEGS = (8, 4, 2, 1)


def add(*args):
    return tuple(map(sum, zip(*args, strict=True)))


def scale(c, x):
    return tuple(c * u for u in x)


def div(x, d):
    assert all(v % d == 0 for v in x)
    return tuple(v // d for v in x)


def bar(x):
    return (x[0] + x[1], -x[1])


def power(x, m):
    v = ONE
    for _ in range(m):
        v = mul(v, x)
    return v


def inverse_trace(x):
    # Find U with Tr(x U / tau)=1, using primitivity.
    a, b = x[1], sum(x)
    u, v = 1, 0
    q, r = 0, 1
    while b:
        d = a // b
        a, b = b, a - d * b
        u, v = v, u - d * v
        q, r = r, q - d * r
    assert abs(a) == 1
    return (a * u, a * q)


def factor(row):
    # Two rows of a rank-one rectangular matrix, integral product.
    A, B = row[: len(row) // 2], row[len(row) // 2 :]
    d = gcd(*A)
    if not d:
        return (0, 1), B
    w = div(A, d)
    j = next(k for k, v in enumerate(w) if v)
    v = B[j] // w[j]
    assert scale(v, w) == tuple(B)
    return (d, v), w


def paired(a, b, m):
    if (a, b) in ((32, 72), (65, 32)):
        i, j, d, L = (8, 4, 1, (3, 1)) if a == 32 else (2, 1, 5, (7, 1))
        k, u = divmod(m, 2)
        J = L if d == 1 else (-1, 3)
        E = mul(power(TI, 2 * m + 2 * (1 - u)), power(J, k))
        if d == 5:
            E = scale((-1) ** k, E)
        D = d ** (k + u)
        V = L if u else (1, 1)
        G = scale(D, power(bar(J), k))
        B = scale(-(11**k), mul(V, E))
        A = add(scale(D, E), scale(-1, B))
        U = inverse_trace(A)
        q = D * V[0] + 11**k * (11 * d) ** u
        return i, j, D, q, {s: mul(v, U) for s, v in ((0, A), (i, B), (i + j, G))}
    if (a, b) == (32, 80):
        i, j, R = 4, 8, (-3, -5)
    elif (a, b) == (64, 48):
        i, j, R = 2, 4, (1, 2)
    else:
        i, j, R = 2, 4, TI
    v = power(R, m)
    eps = mul(v, bar(v))[0]
    assert abs(eps) == 1
    A = mul(T, TAU)
    B = scale(-eps, mul(A, T))
    G = scale(-eps, mul(B, bar(v)))
    if (a, b) == (64, 48):
        G = scale(-1, bar(G))
    # Here the two slices are 1,t.
    return i, j, 1, 0, {0: A, i: B, j: G}


def cubic(j, m):
    W = add((j, 0), T)
    Z = add(W, ONE)
    C = mul(bar(W), bar(Z))
    E = add(C, mul(W, bar(Z)), mul(Z, bar(W)))
    A = add(scale(5 ** (m // 2), E), mul(power((3, 2), m), mul(W, Z)))
    g = gcd(*A)
    if g != 1:
        return g, None
    U = inverse_trace(A)
    B = scale(-(5 ** (m // 2)), mul(U, C))
    B1 = div(mul(power((8, -1), m), bar(B)), 5**m)
    return 1, {0: mul(A, U), 1: B1, 2: scale(-1, mul(power(TI, m), B)), 4: B, 8: B}


def tensor(K):
    assert K[0][1] == 1
    W = []
    for i in range(16):
        ans = 0
        for s, f in K.items():
            w = f
            for bit in LEGS:
                if i & bit:
                    w = mul(w, bar(T) if s & bit else T)
            ans += w[1]
        W.append(ans)
    return W


def splitxy(i, j, D, q, W):
    z, w = (s for s in LEGS if s not in (i, j))
    U = [W[a * j + b * z + c * w] for a, b, c in product(range(2), repeat=3)]
    A = div(U, D)
    B = add(
        [W[i + a * j + b * z + c * w] for a, b, c in product(range(2), repeat=3)],
        scale(q, A),
    )
    for f, X in [((D, -q), A), ((0, 1), B)]:
        g, H = factor(X)
        for k, r in enumerate((H[:2], H[2:])):
            u = {i: f, j: g, z: (1 - k, k), w: r}
            yield [u[s] for s in LEGS]


def splitcubes(j, W):
    rows = [(0, 1), (1, j + 1), (1, j + 2)]
    X = [W[i : i + 4] for i in range(0, 16, 4)]
    assert X[1] == X[2]
    h = j + 1
    A = add(X[3], scale(-2 * h, X[1]), scale(h * h, X[0]))
    B = X[0]
    C = add(X[1], scale(-h, X[0]))
    for f, U in zip(rows, [add(A, scale(-1, C)), add(B, scale(-1, C)), C], strict=True):
        a, b = factor(U)
        yield [f, f, a, b]


def verify(D, M, m, K, terms):
    for group in M:
        if 0 in group:
            assert group == [0, 15]
            continue
        val = (0, 0)
        for i in group:
            if i in K:
                val = add(val, mul(K[i], power(D[i], m)))
            if 15 - i in K:
                val = add(val, scale(-1, mul(bar(K[15 - i]), power(D[i], m))))
        assert val == (0, 0)
        if len(group) > 1:
            a, b = group
            assert D[a] != D[b] and tuple(D[a]) != scale(-1, D[b])
    assert [
        sum(prod(f[x] for f, x in zip(T, u, strict=True)) for T in terms)
        for u in product(range(2), repeat=4)
    ] == tensor(K)


def run():
    data = []
    for a, b, n, _, M, V, D in past(60, "calibrationstwists")["masks"]:
        if n not in (11, 13) or V:
            continue
        start = 10 if n == 11 else (4 if a == 52 else 12)
        for m in (start, start + 1, start + 2, start + 3, 24, 25):
            contents = []
            if n == 11 and m % 2 == 0:
                for j in count():
                    g, K = cubic(j, m)
                    contents.append(g)
                    if K:
                        break
                terms = list(splitcubes(j, tensor(K)))
            else:
                i, z, d, q, K = paired(a, b, m)
                terms = list(splitxy(i, z, d, q, tensor(K)))
            verify(D, M, m, K, terms)
            data.append([a, b, m, contents, K, terms])
    return data


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")

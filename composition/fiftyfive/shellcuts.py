"""One sender for balanced reads, with no board boundary or receiver index."""

import json
from collections import Counter
from functools import cache
from pathlib import Path

import numpy as np

from ..liv_pilot.shells import index, point

K = 32
ALL = (1 << 33) - 1
ODD = sum(1 << j for j in range(1, 32, 2))


def fold(x):
    return x if x < 7 else 7 + (x - 7) % 9


def key(x, y):
    i, j = abs(x), abs(y)
    a = fold(min(i, j))
    b = a + fold(abs(i - j))
    v, w = (a, b) if i < j else (b, a)
    return (-v if x < 0 else v, -w if y < 0 else w)


@cache
def table():
    raw = "".join(json.loads(Path(__file__).with_name("_shellcuts.json").read_text()))
    edges = [(int(u, 36), int(v, 36)) for u, v in zip(raw[::2], raw[1::2], strict=True)]
    names = [p for j in range(61**2) if key(*(p := point(j + 1))) == p]
    assert all(0 <= u < v <= 32 and (v - u) % 2 for u, v in edges)
    return dict(zip(names, edges, strict=True))


def channel(v):
    X = np.zeros((len(v), 33), dtype=np.int16)
    for i, (u, w) in enumerate(v):
        X[i, u] += 1
        X[i, w] += 1
    X[:, [0, 32]] -= 1
    return X.T


def charge(A):
    return A.bit_count() - 2 * (A & ODD).bit_count()


def isolate(edges, token):
    # Bitsets of the components after deleting the edge in question.
    V = [1 << i for i in range(33)]
    for i, (u, v) in enumerate(edges):
        if i == token:
            continue
        X, Y = V[u], V[v]
        assert X != Y
        m = X | Y
        B = m
        while B:
            k = B & -B
            V[k.bit_length() - 1] = m
            B ^= k
    u, v = edges[token]
    U, W = V[u], V[v]
    P, Q = V[0], V[32]
    assert P != Q and U != W
    C = sorted(set(V) - {U, W, P, Q})
    for a, b in ((U, W), (W, U)):
        if a == Q or b == P:
            continue
        y = P | a
        f = {charge(y): y}
        for z in C:
            if 0 in f or 1 in f:
                break
            c = charge(z)
            if c:
                for j, m in list(f.items()):
                    f.setdefault(j + c, m | z)
        if 0 in f or 1 in f:
            B = f[0] if 0 in f else f[1]
            return (B ^ ODD, 1 if B >> u & 1 == (1 - u % 2) else -1)
    raise ArithmeticError(edges)


@cache
def audit(edges):
    X = channel(edges)
    n = len(edges)
    assert np.all(X.sum(axis=0) == 0)
    Y = np.zeros((n, 33), dtype=np.int16)
    for j in range(n):
        U, sign = isolate(edges, j)
        assert U.bit_count() in (16, 17)
        Y[j, :] = [sign * ((U >> i) & 1) for i in range(33)]
    I = np.eye(n, dtype=int)
    assert np.array_equal(Y @ X, I)
    # Subtract row coefficients at the erased sensor and contract
    # every resulting row, with the erased column removed.
    A = Y[None, :, :] - Y.T[:, :, None]
    assert not np.any(A[np.arange(33), :, np.arange(33)])
    assert np.all((A @ X) == I[None, :, :])
    h = np.count_nonzero(A, axis=2)
    assert np.all(h.max(axis=0) == 17)
    return int(np.count_nonzero(h == 17))


def solve(R):
    m = (2 * R + 1) ** 2
    table0 = table()
    counts = Counter()
    for i in range(1, m + 1):
        a, b = point(i)
        E = []
        for u in range(a - 4, a + 5):
            for v in range(b - 4, b + 5):
                if max(abs(u - a), abs(v - b)) == 4 and i < index(u, v) <= m:
                    E.append(table0[key(u, v)])
        if E:
            counts[tuple(sorted(E))] += 1
    return report(counts)


def universal():
    stars = set()
    for i in range(1, 85**2 + 1):
        a, b = point(i)
        E = [
            table()[key(a + x, b + y)]
            for x in range(-4, 5)
            for y in range(-4, 5)
            if max(abs(x), abs(y)) == 4 and index(a + x, b + y) > i
        ]
        stars.add(tuple(sorted(E)))
    return report(Counter(stars))


def report(counts):
    total = sum(len(F) * n for F, n in counts.items())
    high = sum(audit(E) * n for E, n in counts.items())
    return {
        "lists": counts.total(),
        "supports": len(counts),
        "requested": total,
        "lost_cases": total * 33,
        "read17": high,
        "read16": total * 33 - high,
    }


def run(times, inputs):
    S = list(table().values())
    X = channel(S)
    signs = np.count_nonzero(X, axis=0)
    return {
        "vertices": len(S),
        "edges": len(set(S)),
        "writes": {
            int(k): int(np.count_nonzero(signs == k)) for k in sorted(set(signs))
        },
        "radius12": solve(12),
        "unbounded": universal(),
    }

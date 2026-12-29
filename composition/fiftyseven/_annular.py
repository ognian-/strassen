"""Exact integer projection on the narrow, certified slope catalogue."""

from math import gcd

from ..fortyseven.common import past


def table():
    r = past(56, "radiallag")["14"]
    A = {i: t for i, _, _, t in r["rows"] if any(t)}
    return A, r["unit_list"][:22]


def project(A, I):
    """Signed orientation may change, all projections share a common sign."""
    d = len(I)
    X = [A[i] + [int(j == k) for k in range(d)] for j, i in enumerate(I)]
    z = 1
    for j in range(d):
        k = next((k for k in range(j, d) if X[k][j]), None)
        if k is None:
            return
        X[j], X[k] = X[k], X[j]
        y = X[j]
        p = y[j]
        X = [
            [(p * v - x[j] * w) // z for v, w in zip(x, y, strict=True)]
            if k != j
            else x
            for k, x in enumerate(X)
        ]
        z = p
    W = [list(t) for t in zip(*(x[d:] for x in X), strict=True)]
    Y = {
        i: [sum(a * b for a, b in zip(row, u, strict=True)) for u in W]
        for i, row in A.items()
    }
    for j, i in enumerate(I):
        assert Y[i] == [z * int(k == j) for k in range(d)]
    return abs(z), Y


def loss(D, G, H):
    """Return one nonunit residual or zero if all old slots are protected."""
    for a, b in zip(G, H, strict=True):
        v = gcd(a, b)
        if v != 1:
            for x, y in zip(G, H, strict=True):
                v = gcd(v, (x * b - y * a) // D)
                if v == 1:
                    break
        if v != 1:
            return v
    return 0


def odd(A, order):
    """Choose a basis by binary elimination in the prescribed order."""
    seen = {}
    chosen = []
    for i in order:
        t = sum((a % 2) << j for j, a in enumerate(A[i]))
        while t and t.bit_length() in seen:
            t ^= seen[t.bit_length()]
        if t:
            chosen.append(i)
            seen[t.bit_length()] = t
            if len(chosen) == len(A[i]):
                return chosen
    raise AssertionError("insufficient binary rank")

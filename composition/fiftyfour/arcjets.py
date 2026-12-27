"""Lift both coordinates independently, over equal and mixed characteristic."""

import numpy as np

from .arcprices import count, height


def top(a, b, q, m, r, integer):
    p = q**m
    if integer:
        return (b * b - a * a * (a + pow(q, 2 * r, q * p))) % (q * p) == 0
    x = [a // q**i % q for i in range(m)]
    y = [b // q**i % q for i in range(m)]

    def dot(u, j):
        return sum(u[i] * u[j - i] for i in range(1, j))

    value = dot(y, m) + np.zeros_like(y[0])
    for k in range(2, m + 1):
        if k == m - 2 * r or k < m:
            value -= dot(x, k) * (int(k == m - 2 * r) + x[m - k])
    return value % q == 0


def lift(q, M, r, integer):
    a = np.zeros(1, dtype=np.int64)
    b = a.copy()
    checks = 0
    states = []
    differences = []
    calls = []
    addresses = []
    first = None
    for m in range(1, M + 1):
        checks += len(a)
        assert count(q, m, r, m) == len(a) == len(b)
        states.append(len(a))
        if not integer:
            wrong = np.flatnonzero(~top(a, b, q, m - 1, r, True))
            addresses.append(len(wrong))
            if first is None and len(wrong):
                first = [m, int(a[wrong[0]]), int(b[wrong[0]])]
        for n in range(2, m + 1):
            if m == n:
                continue
            base = q**n
            keys = np.unique(a % base + base * (b % base))
            assert len(keys) == count(q, n, r, m)
            calls.append(len(keys))
            if height(n, r) == m + 1:
                differences.append([n, m, len(keys) - count(q, n, r, m + 1)])
        if m == M:
            break
        # The gradient vanishes in the residue field. Thus either all
        # q^2 lifts pass or all fail. Evaluate both rings on the SAME digits.
        ix = top(a, b, q, m, r, integer)
        a, b = a[ix], b[ix]
        d = q**m
        a = np.concatenate([a + i * d for i in range(q) for _ in range(q)])
        b = np.concatenate([b + j * d for _ in range(q) for j in range(q)])
    return {
        "q": q,
        "r": r,
        "ring": "padic" if integer else "series",
        "counts": states,
        "observations": checks,
        "projected": len(calls),
        "series_only": addresses,
        "first": first,
        "last_losses": differences,
    }


def run(times, inputs):
    result = []
    for q, M in ((3, 10), (5, 7), (7, 5)):
        for r in range((M + 1) // 2 + 1):
            a, b = (lift(q, M, r, integer) for integer in (False, True))
            assert a["counts"] == b["counts"]
            result.extend([a, b])
    return {
        "panels": result,
        "checked": sum(p["observations"] for p in result),
        "projected": sum(p["projected"] for p in result),
        "mixed": sum(any(p["series_only"]) for p in result),
    }

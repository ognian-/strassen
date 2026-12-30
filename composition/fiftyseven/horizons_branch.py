"""Two active orders on the deformed branch. A one-bit partition of unreliable slots."""

import json
from itertools import product

from ..fiftysix.twocharts import first, read, series
from .horizons_geometry import BASE


def corrections(n, r, m):
    p = 3
    k, b, h, mode = first(p, n, r)
    q = n if n % p == 0 else n - 1
    eps = -1 if n % p == 0 else 1
    ell = b // 2
    L = abs(k - 2 * r)
    N = h + 1 + m
    M = b + N
    words = {}
    chart = {}
    costs = []
    for tail in product(range(p), repeat=m):
        v = (1, *tail) + (0,) * h
        coeffs = series(p, v, q, L, eps)
        Q = p**N
        A = p**k * read(p, v)
        target = pow(A, n - 1, p**M) * (A + p ** (2 * r)) % p**M
        raw = read(p, coeffs)
        assert target % p**b == 0
        z = target // p**b
        delta = (z - raw) % Q
        assert delta % p ** (h + 1) == 0
        word = tuple(delta // p ** (h + 1 + i) % p for i in range(m))
        for i in range(m + 1):
            assert chart.setdefault(tail[:i], word[:i]) == word[:i]
        assert word not in words
        # Square roots chosen with matching leading sign in actual coordinates.
        y = [1]
        Y = 1
        for i in range(1, N):
            y.append(((coeffs[i] - sum(y[j] * y[i - j] for j in range(1, i))) * 2) % p)
            Y += p**i * (((z - Y * Y) // p**i * 2) % p)
        assert all(
            sum(y[j] * y[i - j] for j in range(i + 1)) % p == v0
            for i, v0 in enumerate(coeffs)
        )
        assert (p**ell * Y) ** 2 % p**M == target
        assert (raw + delta) % Q == z
        words[word] = tail
        costs.append([list(tail), list(word), list(coeffs), y, A, target, p**ell * Y])
    return {"event": [n, r, k, b, h, mode, M], "rows": costs}


def rank3(rows, d):
    B = {}
    for v in rows:
        for i, u in B.items():
            if v[i]:
                v = [(x - v[i] * y) % 3 for x, y in zip(v, u, strict=True)]
        j = next((k for k in range(d) if v[k]), None)
        if j is not None:
            B[j] = [(v[j] * x) % 3 for x in v]
    return len(B)


def updates(d, g):
    # G occupies slots 0,...,g-1. All other slots are known reliable.
    assert 1 <= g <= d + 1
    I = [[int(i == j) for j in range(d)] for i in range(d)]

    def total(V):
        return [sum(a) % 3 for a in zip(*V, strict=True)] if V else [0] * d

    def add(i, j):
        return total([I[i], j])

    if g == 1:
        seq = [{i + 1: v} for i, v in enumerate(I)]
    elif g == d + 1:
        seq = [{i: v, d: total(I[: i + 1])} for i, v in enumerate(I)]
    else:
        h = g // 2
        assert h - 1 <= d + 1 - g
        seq = [{g + i: I[i]} for i in range(h - 1)]
        for i in range(h):
            j = len(seq)
            u = I[i] if i < h - 1 else total(I[: h - 1])
            seq.append({2 * i: I[j], 2 * i + 1: add(j, u)})
        if g % 2:
            j = len(seq)
            seq.append({g - 1: I[j], g - 2: add(j, seq[-1][g - 2])})
        seq.extend({g + i: v} for i, v in enumerate(I[len(seq) :]))
    rows = [[0] * d for _ in range(d + 1)]
    for i, changes in enumerate(seq):
        for j, v in changes.items():
            assert not any(v[i + 1 :])
            rows[j] = v
        for lost in range(g):
            assert rank3(rows[:lost] + rows[lost + 1 :], d) == i + 1
    bill = sum(len(c) for c in seq)
    assert len(seq) == d
    assert bill == d + (0 if g == 1 else d if g == d + 1 else (g + 1) // 2)
    return {"g": g, "writes": bill, "changes": [sorted(c.items()) for c in seq]}


def run(times=None, inputs=None):
    out = {}
    for d in (1, 2, 3, 4, 5, 6, 8, 10, 12, 16):
        out[d] = [
            updates(d, g)
            for g in sorted({d + 1, d // 2, (d + 1) // 2, (d + 2) // 2} - {0})
        ]
    result = {
        "charts": [corrections(n, r, 4) for n, r in [(9, 2), (7, 1)]],
        "schedules": out,
    }
    return json.loads(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    target = BASE / "horizons_branch.json"
    assert json.loads(target.read_text()) == json.loads(json.dumps(run()))

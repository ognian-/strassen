"""Integral even Clifford operators for lifting torus measurements.

Store a matrix unit by its row and column subsets in the Fock basis.
Use object arrays for exact arithmetic, including the non-toral checks.
"""

from collections import Counter
from itertools import combinations, product
from math import comb, prod

import numpy as np


def side(i, a):
    """Sign of moving the basis vector for bit i past the preceding bits in a."""
    return -1 if ((i - 1) & a).bit_count() % 2 else 1


def bits(n):
    return [1 << j for j in range(n)]


def entries(n, a, b):
    """Formula (2), triples of degree, matrix position and coefficient."""
    d = a ^ b
    if d.bit_count() & 1:
        return
    h = d.bit_count() // 2
    z = [i for i in bits(n) if not d & i]
    for j in range(len(z) + 1):
        for changes in combinations(z, j):
            flip = sum(changes)
            u = prod(side(i, d) for i in changes)
            for s in range(h + 1):
                yield j + 2 * s, (a ^ flip, b ^ flip), u * (-1) ** s * comb(h, s)


def contraction(n, M):
    """Apply the defining Clifford contraction to a sparse matrix."""
    out = Counter()
    for (a, b), x in M.items():
        for i in bits(n):
            # Creation on the left and contraction on the right, or vice versa.
            if bool(i & a) == bool(i & b):
                out[a ^ i, b ^ i] += x * side(i, a) * side(i, b)
    return out


def check_units(n):
    """Clear denominators in the recurrence from differentiating (1)."""
    masks = range(2**n)
    data = Counter()
    for a, b in product(masks, repeat=2):
        layers = [Counter() for _ in range(n + 1)]
        for j, (u, v), k in entries(n, a, b):
            assert (u ^ a).bit_count() % 2 == (v ^ b).bit_count() % 2 == j % 2
            layers[j][u, v] += k
            data[j, abs(k)] += 1
        if (a ^ b).bit_count() % 2:
            assert not any(layers)
            continue
        assert layers[0] == Counter({(a, b): 1})
        for j in range(n + 1):
            y = contraction(n, layers[j])
            if j:
                y.subtract({k: (n - j + 1) * v for k, v in layers[j - 1].items()})
            if j < n:
                y.subtract({k: (j + 1) * v for k, v in layers[j + 1].items()})
            assert not any(y.values())
    return {
        "n": n,
        "even_units": 2 ** (2 * n - 1),
        "nonzero_entries": sum(data.values()),
        "maximum": max(k for _, k in data),
        "bins": [[j, k, v] for (j, k), v in sorted(data.items())],
    }


def creation(n, i):
    mask = 1 << i
    a = np.zeros((2**n, 2**n), dtype=object)
    for m in range(2**n):
        if not m & mask:
            a[m + mask, m] = side(mask, m)
    return a


def operations(n, M):
    ans = [np.zeros_like(M) for _ in range(n + 1)]
    for a, b in zip(*M.nonzero(), strict=True):
        for j, (u, v), k in entries(n, int(a), int(b)):
            ans[j][u, v] += k * M[a, b]
    return ans


def blocks(M):
    return tuple(
        sum(int(M[j, j]) for j in range(len(M)) if j.bit_count() % 2 == i)
        for i in range(2)
    )


def off_torus():
    n = 4
    m = 2**n
    I = np.eye(m, dtype=object)
    p = [creation(n, i) for i in range(n)]
    q = [x.T for x in p]

    def word(*seq):
        g = h = I
        for a, b, t in seq:
            u = t * a @ b
            assert not np.any(u @ u)
            g, h = g @ (I + u), (I - u) @ h
        assert np.array_equal(g @ h, I)
        # Verify conjugation preserves the span of the hyperbolic generators.
        for x in p + q:
            y = g @ x @ h
            check = sum(y[1 << j, 0] * p[j] + y[0, 1 << j] * q[j] for j in range(n))
            assert np.array_equal(y, check)
        return g, h

    A, B = word((p[0], p[1], 3), (q[2], q[3], 1), (p[0], q[2], -1))
    X, Y = word((q[1], q[0], 1), (p[3], p[2], 2), (p[2], q[0], 1))
    H, K = word((p[1], q[2], 1), (p[0], p[2], 2), (q[0], q[3], -1))
    assert np.any(A @ X - X @ A)

    def evaluate(g, h):
        F = [g @ t for t in operations(n, h)]
        C = [(H @ g @ K) @ t for t in operations(n, H @ h @ K)]
        for f, u in zip(F, C, strict=True):
            assert np.array_equal(H @ f @ K, u)
        return F

    F, G = evaluate(A, B), evaluate(X, Y)
    tau = p[3] + q[3]
    assert np.array_equal(tau @ tau, I)
    R = evaluate(tau @ A @ tau, tau @ B @ tau)
    S = evaluate(tau @ X @ tau, tau @ Y @ tau)
    tab = [[blocks(f @ g) for g in G] for f in F]
    other = [[blocks(f @ g)[::-1] for g in S] for f in R]
    assert tab == other and any(a != b for row in tab for a, b in row)
    return tab


def run():
    return {
        "recurrence": [check_units(n) for n in range(2, 6)],
        "noncommuting": off_torus(),
    }

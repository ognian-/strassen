"""Check the truncated-polynomial representations on every element and product.

A sparse dictionary holds the coefficient matrices over the prime field.
The socle test uses inclusion of column spaces over that field independently
of the leading coefficient calculation. Only small integer entries occur.
"""

from collections import Counter
from itertools import product

import numpy as np


def rank(a, p):
    b = a % p
    k = 0
    for j in range(b.shape[1]):
        pivots = np.flatnonzero(b[k:, j])
        if not len(pivots):
            continue
        i = k + int(pivots[0])
        b[[k, i]] = b[[i, k]]
        b[k] = (b[k] * pow(int(b[k, j]), -1, p)) % p
        factors = b[:, j].copy()
        factors[k] = 0
        b -= factors[:, None] * b[k]
        b %= p
        k += 1
        if k == len(b):
            break
    return k


def clean(a, p, length):
    return {i: x % p for i, x in a.items() if i < length and np.any(x % p)}


def mul(a, b, p, length):
    c = {}
    for i, x in a.items():
        for j, y in b.items():
            if i + j < length:
                c[i + j] = c.get(i + j, 0) + x @ y
    return clean(c, p, length)


def powers(g, r, p, length):
    table = [{0: np.eye(len(g[0]), dtype=int)}]
    for _ in range(r):
        table.append(mul(table[-1], g, p, length))
    assert same(table[0], table[-1])
    assert not any(same(x, table[0]) for x in table[1:-1])
    return table[:-1]


def same(a, b):
    return a.keys() == b.keys() and all(np.array_equal(a[i], b[i]) for i in a)


def socle(a, n, p, length):
    """Dimension added on adjoining all degree length−1 basis vectors."""
    full = n * length
    image = np.zeros((full, full + n), dtype=int)
    for k, x in a.items():
        for j in range(length - k):
            i = j + k
            image[i * n : i * n + n, j * n : j * n + n] = x
    image[-n:, -n:] = np.eye(n, dtype=int)
    return rank(image, p) - rank(image[:, :full], p)


def check(name, p, length, rep, law):
    ident = next(iter(rep))
    eye = rep[ident][0]
    n = len(eye)
    assert same(rep[ident], {0: np.eye(n, dtype=int)})
    depths, leading, erased = Counter(), Counter(), 0
    for a, first in rep.items():
        for b, second in rep.items():
            assert same(mul(first, second, p, length), rep[law(a, b)]), (name, a, b)
        if a == ident:
            continue
        delta = clean({**first, 0: first[0] - eye}, p, length)
        assert delta and not socle(delta, n, p, length)
        k = min(delta)
        depths[k] += 1
        leading[rank(delta[k], p)] += 1
        erased += 0 not in delta
    return {
        "group": name,
        "characteristic": p,
        "length": length,
        "dimension": n,
        "order": len(rep),
        "products": len(rep) ** 2,
        "depths": dict(depths),
        "leading_ranks": dict(leading),
        "zero_differences_mod_t": erased,
        "full_socle_differences": len(rep) - 1,
    }


def order_eight(quaternion):
    i = np.eye(2, dtype=int)
    m = np.array([[0, 0], [1, 0]])
    d = m.T.copy()
    if quaternion:
        p, l = 5, 1
        g, h = {0: np.diag([2, -2])}, {0: d - m}
    else:
        p, l = 2, 3
        g, h = {0: i, 1: i + m}, {0: i, 1: d, 2: m}
        assert socle({1: d}, 2, 2, 2) == 1
        assert socle({1: d, 2: m}, 2, 2, 3) == 0
    gs = powers(g, 4, p, l)
    hs = powers(h, 4 if quaternion else 2, p, l)
    mat = {(a, b): mul(gs[a], hs[b], p, l) for a, b in product(range(4), range(2))}

    def law(x, y):
        a, b = x
        c, f = y
        return (a + (-1) ** b * c + 2 * quaternion * b * f) % 4, (b + f) % 2

    return check("Q8" if quaternion else "D8", p, l, mat, law)


def heisenberg():
    # Restrict scalars from F9, with gamma^2=-1, to F3.
    m = np.diag([1, 1], -1)
    d = np.diag([1, 2], 1)
    assert np.array_equal((d @ m - m @ d) % 3, np.eye(3))
    gamma = np.array([[0, -1], [1, 0]])
    two = np.eye(2, dtype=int)
    eye = np.eye(6, dtype=int)
    rep = {}
    for a, b, w in product(range(3), repeat=3):
        v = (
            np.kron(a * d + b * m, two)
            + a * eye
            + b * np.kron(np.eye(3, dtype=int), gamma)
        )
        rep[a, b, w] = clean({0: eye, 1: v, 2: 2 * (v @ v) + w * eye}, 3, 3)

    def law(x, y):
        a, b, w = x
        c, f, z = y
        return (a + c) % 3, (b + f) % 3, (w + z + 2 * (a * f - b * c)) % 3

    return check("Heisenberg(3)", 3, 3, rep, law)


def order_nine_generator():
    # g^9=h^3=1, h g h^{-1}=g^4.  Use the Q-commuting pair at N=36.
    # lambda(g)=1+t^12, theta(h)=1+t^15, Q=lambda(g^{-3})=1-t^36.
    p, length = 3, 37
    eye = np.eye(3, dtype=int)
    u = {0: eye, 18: np.diag([1, 1], -1)}
    # Substitute (1-t^36)x-t^18 on the basis 1,x,x^2.
    v = {0: eye, 18: -np.diag([1, 2], 1), 36: np.diag([0, -1, -2]) + np.diag([1], 2)}
    vu = mul(v, u, p, length)
    assert same(vu, mul({0: eye, 36: -eye}, mul(u, v, p, length), p, length))
    g = mul({0: eye, 12: eye}, v, p, length)
    h = mul({0: eye, 15: eye}, u, p, length)
    gs, hs = powers(g, 9, p, length), powers(h, 3, p, length)
    rep = {(a, b): mul(gs[a], hs[b], p, length) for a, b in product(range(9), range(3))}

    def law(x, y):
        a, b = x
        c, f = y
        return (a + 4**b * c) % 9, (b + f) % 3

    return check("C9 semidirect C3", p, length, rep, law)


def run():
    return {
        "cases": [
            order_eight(True),
            order_eight(False),
            heisenberg(),
            order_nine_generator(),
        ],
        "D8_missing_dimensions_on_reflection": [1, 0],
        "D8_truncations": [2, 3],
        "Heisenberg_scalar_field": "F9 acting in dimension two over F3",
    }

"""LXI. Integral octic readback, conjugate actions, and curved cancellations."""

from fractions import Fraction
from itertools import product
from math import lcm

import numpy as np

from .observations import emit
from .strata import smith_two

R = tuple(range(8))
E = tuple(range(6))
F = (1, 2, 3, 5, 6, 7)
PAIR = list(product(R, repeat=2))
BASIS = list(product(E, repeat=2))
BITS = [
    (g, h)
    for g in (1, 3, 5, 7)
    for h in range(0, 8, 2)
    if h % 4 == (0 if g in (1, 3) else 2)
]


def det(a):
    t = a.copy().astype(object)
    # Bareiss for the small Gram and comparison determinants.
    d = 1
    s = 1
    for i in range(len(t) - 1):
        if not t[i, i]:
            k = next(j for j in range(i + 1, len(t)) if t[j, i])
            t[[i, k]] = t[[k, i]]
            s = -s
        t[i + 1 :, i + 1 :] = (
            t[i, i] * t[i + 1 :, i + 1 :] - t[i + 1 :, i, None] * t[i, None, i + 1 :]
        ) // d
        d = t[i, i]
    return int(s * t[-1, -1])


def one(i):
    """Integral coordinates modulo sums on each parity."""
    return [int(i == j) if i < 6 else -int(i % 2 == j % 2) for j in E]


def axes(b):
    return np.einsum("ia,jb->ijab", b, b).reshape(len(b) ** 2, -1)


def mat():
    return axes(np.array([one(i) for i in R], dtype=np.int64))


def gram():
    b = np.array([[8 * int(i == j) - 2 * int(i % 2 == j % 2) for j in E] for i in E])
    return 8 * axes(b)


def periods():
    # Pham charges after shifting c in the signed model to i*2^(1/4) in
    # the all-plus model. The first coordinate of each triple is unrotated.
    b = np.array(
        [[int((2 + r + u) % 8 == 1) - int((2 + r + u) % 8 == 7) for u in R] for r in R]
    )
    return -axes(b)


def field(g, h):
    m = mat()
    # a -> zeta^h a, i -> i^g
    return (1 if g % 4 == 1 else -1) * np.array(
        [m[8 * ((g * i + h) % 8) + (g * j + h) % 8] for i, j in BASIS]
    )


def galois():
    k = gram()
    acts = {x: field(*x) for x in BITS}
    for (g, h), u in acts.items():
        assert np.array_equal(u @ k @ u.T, k)
        for (f, l), v in acts.items():
            assert np.array_equal(u @ v, acts[g * f % 8, (l + f * h) % 8])
    n = sum(acts.values())
    assert np.array_equal(n @ n, 8 * n)
    rank = int(n.trace() // 8)
    return [[g, h, int(acts[g, h].trace())] for g, h in BITS], rank, smith_two(n, rank)


def marked():
    m = mat()

    def eb(r):
        total = sum(
            m[8 * ((r + t) % 8) + (-t) % 8] - m[8 * ((r + t + 4) % 8) + (-t) % 8]
            for t in R
        )
        assert not np.any(total % 2)
        return total // 2

    return np.array([eb(0), eb(-2), -eb(1), -eb(-1)])


def z(t):
    return np.array(
        [int(t % 8 == j) - int(t % 8 == j + 4) for j in range(4)], dtype=np.int64
    )


def phase(k, l):
    return np.array([z(k * r + l * s) for r, s in BASIS]).T


def equations(u, v):
    # The tangent is t'=v/u. Fourier coefficients attached to the two
    # terms which reach the high/high pole block.
    def times(x):
        return np.array([sum(x[i] * z(i + j) for i in range(4)) for j in range(4)]).T

    return {
        (k, l): times(u) @ phase(k + 4, l + 4) + times(v) @ phase(k, l)
        for k, l in product((1, 2, 3), repeat=2)
    }


def kernel(rows):
    # Integral rational reduction by ordinary gcd-normalized row exchanges
    # and direct verification of exact kernel witnesses.
    a = rows.copy().astype(object)
    r = 0
    piv = []
    for j in range(a.shape[1]):
        t = next((k for k in range(r, len(a)) if a[k, j]), None)
        if t is None:
            continue
        a[[t, r]] = a[[r, t]]
        for k in range(len(a)):
            if k != r and a[k, j]:
                a[k] = a[k] * a[r, j] - a[r] * a[k, j]
                d = np.gcd.reduce(a[k], initial=0)
                if d:
                    a[k] //= d
        piv.append(j)
        r += 1
    w = [j for j in range(a.shape[1]) if j not in piv]
    ans = np.zeros((len(w), a.shape[1]), dtype=np.int64)
    for k, j in enumerate(w):
        den = 1
        for i, b in enumerate(piv):
            den = np.lcm(den, a[i, b])
        v = [0] * a.shape[1]
        v[j] = den
        for i, b in enumerate(piv):
            v[b] = -den * a[i, j] // a[i, b]
        v = np.array(v, dtype=np.int64)
        ans[k] = v // np.gcd.reduce(v)
    assert not np.any(rows.astype(object) @ ans.T)
    return ans


def compact(a):
    return [[i, int(a[i])] for i in np.flatnonzero(a).tolist()]


def motion():
    a, b, c, d = marked()
    w = np.array([a + c - d, b + c + d])
    u = 3 * z(0)
    v = z(0) - 2 * z(1) - 2 * z(3)
    e = equations(u, v)
    first = np.vstack(list(e.values()))
    zero = np.vstack([phase(i, j) for i, j in product((1, 2, 3), repeat=2)])
    diag = np.vstack([phase(i, j) for i, j in e if 2 * (i + j + 4) - i * j != 11])
    curves = np.vstack([first, diag])
    kfirst = kernel(first)
    kcurve = kernel(curves)
    kbase = kernel(zero)
    assert not np.any(curves @ w.T)
    damaged = curves @ kfirst.T
    i = next(i for i, row in enumerate(damaged.T) if any(row))
    kline = {}
    for t in (1, -1):
        reg = np.vstack(list(equations(z(0), t * z(0)).values()))
        kline[str(t)] = [len(kernel(reg)), [int(any(reg @ x)) for x in marked()]]
    rev = np.vstack(list(equations(v, u).values()))
    assert not all(not any(rev @ x) for x in w)
    forbidden = mat() @ first.T
    assert np.all(np.any(forbidden != 0, axis=1))
    return {
        "ranks": [len(kfirst), len(kcurve), len(kbase)],
        "lines": kline,
        "marked": [compact(x) for x in w],
        "degrees": [(i, j, 2 * (i + j + 4) - i * j) for i, j in e],
        "third_failure": [compact(kfirst[i]), compact(damaged[:, i])],
        "first_pivots": [np.flatnonzero(row).tolist()[0] for row in forbidden],
        "reverse": [compact(rev @ x) for x in w],
    }


def spanning():
    """Parents of each of the 7 nonroot vertices in K4,4."""
    answer = []
    for p in product(range(4), repeat=7):
        a = (-1,) + tuple(x + 4 for x in p[:3]) + p[3:]
        seen = [0]
        for x in seen:
            seen.extend(i for i, y in enumerate(a) if y == x)
        if len(seen) == 8:
            answer.append([(v, a[v]) for v in seen[1:]])
    assert len(answer) == 4096
    return np.array(answer)


def menu(w, edges):
    ar = np.zeros((8, 8, len(w)), dtype=np.int64)
    ar[:6, :6] = w.reshape(len(w), 6, 6).transpose(1, 2, 0)
    output = ar.copy()
    counts = []
    for a, b in product((0, 1), repeat=2):
        t = ar[a::2, b::2]
        offsets = np.zeros((len(edges), 8, len(w)), dtype=np.int64)
        ix = np.arange(len(edges))
        for edge in edges.transpose(1, 2, 0):
            x, p = edge
            offsets[ix, x] = -offsets[ix, p] - t[np.minimum(x, p), np.maximum(x, p) - 4]
        allpts = t + offsets[:, :4, None, :] + offsets[:, None, 4:, :]
        cost = np.any(allpts != 0, axis=3).sum(axis=(1, 2))
        j = cost.argmin()
        output[a::2, b::2] = allpts[j]
        counts.append([int(cost[j]), int((cost == cost[j]).sum())])
    coeff = output.reshape(64, -1).T
    assert np.array_equal(coeff @ mat(), w)
    return counts, [compact(x) for x in coeff]


def duals():
    p = periods()
    m = mat()
    rows = [8 * i + j for i, j in BASIS]
    assert np.array_equal(m @ p[rows], p)
    assert set(p.ravel()) == {-1, 0, 1}
    # Consecutive differences of two chains, one for each parity.
    u = np.array(
        [[int((2 + r + v) % 8 == 1) - int((2 + r + v) % 8 == 7) for v in E] for r in E]
    )
    assert abs(det(u)) == 1
    inv = np.rint(np.linalg.inv(u)).astype(np.int64)
    assert np.array_equal(u @ inv, np.eye(6, dtype=np.int64))
    assert np.array_equal(-p[rows][:, rows] @ axes(inv), np.eye(36, dtype=np.int64))
    return u.tolist(), inv.tolist(), [int((p[0] == j).sum()) for j in (-1, 0, 1)]


def readback(affine, plane):
    """Least integral multiplier and actual surface terms for the indicated sector.

    Input is the ordered 6 by 6 list of two-slot Pham readings flattened by
    rows, then the degree-one plane reading. Use integers or fractions.
    """
    if len(affine) != 36:
        raise ValueError("36 affine readings required")
    if any(
        not isinstance(x, (int, Fraction)) or isinstance(x, bool)
        for x in [*affine, plane]
    ):
        raise TypeError("use exact integer or Fraction readings")
    _, inv, _ = duals()
    q = -np.array([Fraction(x) for x in affine], dtype=object) @ axes(
        np.array(inv, dtype=object)
    )
    mult = lcm(plane.denominator, *(x.denominator for x in q))
    terms = [int(mult * x) for x in q]
    return {
        "multiplier": mult,
        "H": int(plane * mult) - 2 * sum(terms),
        "surfaces": [[r, s, v] for (r, s), v in zip(BASIS, terms, strict=True) if v],
    }


def examples(w):
    b = sum((-1) ** j * mat()[18 * j] for j in range(4))
    z = np.zeros(36, dtype=np.int64)
    cases = [
        (b, 2, Fraction(0)),
        (z, 1, Fraction(1, 2)),
        (w[0], 8, Fraction(0)),
        (w[1], 8, Fraction(0)),
        (3 * b + w[0], 8, Fraction(-5, 7)),
    ]
    rows = [8 * i + j for i, j in BASIS]
    p = periods()[rows][:, rows]
    out = []
    for q, n, h in cases:
        affine = [Fraction(int(x), n) for x in q @ p]
        a = readback(affine, h)
        v = np.zeros(36, dtype=np.int64)
        for i, j, t in a["surfaces"]:
            v[i * 6 + j] = t
        assert np.array_equal(n * v, a["multiplier"] * q)
        assert a["H"] + 2 * int(v.sum()) == a["multiplier"] * h
        out.append(a)
    return out


def run():
    k = gram()
    w = marked()
    a, b, c, d = w
    assert np.array_equal(w @ k @ w.T, 2048 * np.eye(4, dtype=np.int64))
    z = np.array([a + c - d, b + c + d])
    assert np.array_equal(z @ k @ z.T, 6144 * np.eye(2, dtype=np.int64))
    assert smith_two(w, 4) == [4]
    edges = spanning()
    return {
        "inverse": examples(z),
        "dual": duals(),
        "gram": [det(k).bit_length() - 1, smith_two(k, 36, 9)],
        "galois": galois(),
        "motion": motion(),
        "recipes": [menu(z[q], edges) for q in [[0], [1], [0, 1]]],
        "first_half": [int(k[0, 0]), int(k[0, 0] // 4)],
        "basis": [compact(x) for x in w],
    }


if __name__ == "__main__":
    emit(run)

"""Anisotropic smooth patch controls and exact prices of choosing last exits."""

from collections import Counter
from itertools import pairwise
from math import factorial, log, pi, prod, sqrt
from time import perf_counter

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu
from scipy.special import gammaln, j0, jn_zeros
from sympy import Matrix

from ..fiftyfour.walkfaces import patch
from ._ulamsites import rounded

ZERO = float(jn_zeros(0, 1)[0])
LAMBDA = pi * sqrt(3) * ZERO**2


def weights(n, span, shape, both=True):
    s = np.arange(-span, span) + 0.5
    x = s[:, None] / span
    y = s[None, :] / span
    if shape == "square":
        f = np.where(
            (abs(x) < 0.5) & (abs(y) < 0.5), np.cos(pi * x) * np.cos(pi * y), 0
        )
    else:
        z = (2 * pi / sqrt(3)) * (x * x + y * y - x * y)
        f = np.where(z < 1, j0(ZERO * np.sqrt(z)), 0)
    i, j = np.where(f > 0)
    amp = f[i, j] ** 2
    assert len(amp) > 0

    def allocate(q):
        if not q:
            return np.zeros_like(i)
        assert q >= len(amp)
        v = (q - len(amp)) * amp / amp.sum()
        w = np.floor(v).astype(np.int64)
        # Rounded fractional keys make ties reproducible across symmetric cells.
        rank = np.argsort(np.round(w - v, 8), kind="stable")
        w += 1
        w[rank[: int(q - w.sum())]] += 1
        assert w.min() >= 1 and w.sum() == q
        return w

    p = n // 2 if both else n
    return i - span, j - span, allocate(p), allocate(n - p)


def traffic(n, span, shape, both):
    xs, ys, A, B = weights(n, span, shape, both)
    edges = Counter()
    for x, y, a, b in zip(
        xs.tolist(), ys.tolist(), A.tolist(), B.tolist(), strict=True
    ):
        p = (x, y)
        d = (x + 1, y + 1)
        for t, charge in [((x + 1, y), a), ((x, y + 1), b)]:
            if charge:
                for e in pairwise([p, t, d, p]):
                    edges[e] += charge
    return edges


def exact(M, totals, counts):
    tree = int(Matrix(M.toarray()).det(method="domain-ge"))
    assert tree > 0
    p = tree * prod(factorial(int(v) - (i != 0)) for i, v in enumerate(totals))
    q = prod(factorial(int(x)) for x in counts)
    assert p % q == 0
    return tree, p // q


def prices(edges, force=False):
    points = sorted({a for a, _ in edges})
    # Pick a most-visited root and translate it to the origin implicitly.
    ids = {a: i for i, a in enumerate(points)}
    I, J, V = np.array(
        [[ids[a], ids[b], v] for (a, b), v in sorted(edges.items())], dtype=np.int64
    ).T
    v = np.bincount(I, V).astype(np.int64)
    assert np.array_equal(v, np.bincount(J, V))
    root = int(v.argmax())
    I = np.where(I == root, 0, np.where(I == 0, root, I))
    J = np.where(J == root, 0, np.where(J == 0, root, J))
    v[0], v[root] = v[root], v[0]
    lap = coo_matrix((-V, (I, J)), shape=(len(v), len(v))).tocsc()
    lap.setdiag(v)
    M = lap[1:, 1:]
    log_free = float(np.log(v[1:]).sum())
    local = float(gammaln(v + 1).sum() - gammaln(V + 1).sum())
    extra = {}
    if force or (len(v) <= 95 and v.sum() <= 10000):
        tree, mass = exact(M, v, V)
        log_tree = log(tree)
        assert abs(local - log_free + log_tree - log(mass)) < 1e-8
        extra = {"trees": str(tree), "based": str(mass)}
    else:
        log_tree = float(np.log(np.abs(splu(M).U.diagonal())).sum())
    least = np.full_like(v, int(v.max()))
    np.minimum.at(least, I, V)
    simple = float(np.log(v[1:] / least[1:]).sum())
    toll = log_free - log_tree
    assert -1e-7 <= toll <= simple + 1e-7
    L = int(v.sum())
    ideal = L * log(3)
    scale = sqrt(L * log(L))
    return {
        "sites": len(v),
        "faces": len(edges) - len(v) + 1,
        "root_visits": int(v[0]),
        "log_tree": rounded(log_tree),
        "losses": [float(f"{t:.9g}") for t in (ideal - local, log_free, simple, toll)],
        "constant": float(f"{(ideal - local + toll) / scale:.8g}"),
        **extra,
    }


def run(times, inputs):
    result = {"zeros": [rounded(ZERO), rounded(LAMBDA), rounded(sqrt(LAMBDA / 3))]}
    triangular = []
    for k in range(1, 11):
        n = k * (k + 1) // 2
        e, F = patch(n)
        row = prices(Counter(e), True)
        actual = int(row["based"]) // row["root_visits"]
        assert actual == int(row["trees"]) * 2 ** ((k - 1) * (k - 2) // 2)
        assert row["faces"] == len(F) == 2 * n - k
        triangular.append([n, row["trees"], str(actual), row["constant"]])
    result["triangular"] = triangular
    for exponent in (8, 10, 12, 16, 20, 24, 28):
        stamp = perf_counter()
        n = 1 << exponent
        L = 3 * n
        tests = {}
        for shape, both in (("disk", True), ("square", True), ("disk", False)):
            lam = LAMBDA if shape == "disk" else 4 * pi * pi
            cost = lam / 3 * (1 if both else 4 / 3)
            span = 2 * round((cost * L / log(L)) ** 0.25 / 2)
            tests[f"{shape}/{1 + int(both)}"] = [
                span,
                rounded(sqrt(cost)),
                prices(traffic(n, span, shape, both)),
            ]
        result[str(n)] = tests
        times[str(n)] = perf_counter() - stamp
    return result

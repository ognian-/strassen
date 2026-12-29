"""Whole inverse cost, one loss, and physical readings on optimal frames."""

from collections import Counter
from math import gcd
from time import perf_counter

import numpy as np

from ..fiftyfour import _addresses as ad
from ..fortyseven.common import get, past
from ..lv_pilot import diagonals as dl
from ._puncture import readings, solve
from ._recoverframe import install

REQUIRES = ("puncture",)


def physical(p, coordinate):
    """Two positive records with identical proper marginals."""
    _, H, M = ad.panel(p)
    v = H[M, coordinate]
    P, N = M[v > 0], M[v < 0]
    assert len(P) == len(N) == 2 ** (p - 1)

    def marginals(S):
        return Counter(
            int(x) ^ (1 << i) for x in S for i in range(2 * p) if int(x) >> i & 1
        )

    assert marginals(P) == marginals(N)
    starts = dl.representatives(p)
    data = {}
    for name in ["physical", "raw"]:
        words = [starts[int(i)] if name == "physical" else 1 + int(i) for i in M]
        a, b = np.array([dl.shells.point(k) for k in words]).T
        hist = []
        families = []
        for val in [a + b, a - b, np.maximum(abs(a), abs(b))]:
            tags, idx = np.unique(val, return_inverse=True)
            pos = np.bincount(idx[v > 0], minlength=len(tags))
            neg = np.bincount(idx[v < 0], minlength=len(tags))
            z = pos - neg
            h = int(abs(z).argmax())
            families.append(
                [
                    int(tags[h]),
                    int(pos[h]),
                    int(neg[h]),
                    int(abs(z).sum()),
                    int((z != 0).sum()),
                ]
            )
            hist.append(z.tolist())
        data[name] = families
        if name == "physical":
            actual = hist[0] + hist[1]
    return {
        "target": coordinate,
        "size": len(P),
        "first": list(map(int, [P[0], N[0]])),
        **data,
    }, actual


def norms(costs, names):
    peak = max(range(len(costs)), key=lambda i: costs[i][0])
    least = sum(v[1] for v in costs)
    achieved = sum(v[2] for v in costs)
    assert achieved >= least
    return {
        "cap": costs[peak][0],
        "location": int(names[peak]),
        "minimum_sum": least,
        "sum_at_cap": achieved,
    }


def recovery(g, outside, installed):
    """Each entry is a scalar on the quotient left by one deletion."""
    v = sorted(outside)
    residual = list(map(abs, g))
    assert gcd(*residual) == 1
    polys = [[] for _ in g]
    for i, name in enumerate(v):
        for j, a in enumerate(outside[name]):
            if gcd(a, residual[j]) == 1:
                polys[j].append(i)
    order = sorted(range(len(g)), key=lambda i: len(polys[i]))
    smallest = order[0]
    direct = [v[i] for i in range(len(v)) if all(i in z for z in polys)]
    price = 1 if direct else None
    example = direct[:1]
    tests = []
    impossible = [
        installed[k]
        for k, r in enumerate(residual)
        if gcd(r, *(outside[y][k] for y in v)) != 1
    ]
    if not impossible:
        buys, tests = install(residual, [outside[k] for k in v])
        price = len(buys)
        example = [v[k] for k in buys]
        assert bool(direct) == (price <= 1)
    if price:
        assert all(
            gcd(r, *(outside[y][k] for y in example)) == 1
            for k, r in enumerate(residual)
        )
    return {
        "unrepairable": impossible,
        "already": residual.count(1),
        "zero": residual.count(0),
        "available": sorted(Counter(map(len, polys)).items()),
        "least": [installed[smallest], [v[i] for i in polys[smallest]]],
        "common": direct,
        "price": price,
        "extra": example,
        "checks": tests,
    }


def check(g, W, installed):
    """Multiply each proposed reconstruction back using the actual readings."""
    S = W[installed]
    n = len(installed) - 1
    columns = [[(k, int(c[k])) for k in np.flatnonzero(c).tolist()] for c in S.T]
    result = [sum(g[i] * a for i, a in C) for C in columns]
    assert result == [0] * n
    return columns


def frame(p, key, inputs):
    W, base, extra, Q, t, d = inputs
    n = len(base)
    terms = list(solve(Q, t, d, key))
    (D, _, _), g = terms.pop()
    installed = list(base) + [extra[key[-1]]]
    names = list(extra)
    if len(key) > 1:
        j, w, _u = key
        names.append(base[j])
        installed[j] = extra[w]
    assert len(set(installed)) == n + 1
    columns = check(g, W, installed)
    population = norms([x for x, _ in terms[:n]], range(n))
    charges = {a: ((1, 1, 1) if any(W[a]) else (0, 0, 0)) for a in base}
    outside = {}
    for a, (cost, v) in zip(names, terms[n:], strict=True):
        charges[a] = cost
        if a not in installed:
            outside[a] = v
    catalogue = norms([charges[k] for k in range(len(W))], range(len(W)))
    proof = population["location"]
    sample, real = physical(p, proof)
    assert real == W[:, proof].tolist()
    answers = terms[proof][1]
    assert sum(answers[j] * real[k] for j, k in enumerate(installed)) == 1
    for i, (_, a) in enumerate(terms):
        expected = (
            ([0] * i + [1] + [0] * (n - i - 1)) if i < n else W[names[i - n]].tolist()
        )
        assert all(
            sum(a[j] * y for j, y in col) == x
            for x, col in zip(expected, columns, strict=True)
        )
    return {
        "key": list(key),
        "dropped": base[key[0]] if len(key) > 1 else None,
        "bought": ([installed[key[0]]] if len(key) > 1 else []) + [installed[-1]],
        "determinant": D,
        "population": population,
        "catalogue": catalogue,
        "largest_minor": max(map(abs, g)),
        "erasure": recovery(g, outside, installed),
        "positive": sample,
    }


def run(times, inputs):
    result = {}
    p0 = get("puncture", inputs)
    old = past(56, "readback")
    for p in (6, 7):
        start = perf_counter()
        block = readings(p)
        src = p0[str(p)]
        F = [(src["extra"].index(old[str(p)]["extensions"]["population0"]["address"]),)]
        for field in ("population", "catalogue"):
            for z in src[field]["finalists"]:
                if tuple(z[:3]) not in F:
                    F.append(tuple(z[:3]))
        values = [frame(p, key, block) for key in F]
        for field in ("population", "catalogue"):
            assert (
                values[0][field]["cap"] == old[str(p)]["optimal"][field]["minimum"][0]
            )
            for j, w, u, lo, hi in src[field]["finalists"]:
                assert lo <= values[F.index((j, w, u))][field]["cap"] <= hi
        result[str(p)] = values
        times[str(p)] = perf_counter() - start
    return result

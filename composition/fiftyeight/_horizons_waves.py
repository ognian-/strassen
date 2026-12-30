"""Cumulative jumps from a quotient recurrence, conditional wave scores and mixed centre tests."""

import functools
import json
import operator
from math import isqrt, pi

import numpy as np

from ..fiftyfive.ulamfields import PREFIX, WHEEL
from ..fiftyseven.horizons_geometry import BASE, overlap
from ..fiftyseven.waveinside import phase

PANELS = ("zero", "translated", "next")


def rounded(x):
    return float(f"{x:.10g}")


def primes(n):
    p = np.ones(n + 1, dtype=bool)
    p[:2] = False
    for i in range(2, isqrt(n) + 1):
        if p[i]:
            p[i * i :: i] = False
    return np.flatnonzero(p)


def previous(x):
    """psi(x). Sieve log(j), j=2...x at all needed integer quotients."""
    a = isqrt(x)
    high = x // (a + 1)
    n = np.r_[x // np.arange(1, high + 1), np.arange(a, 0, -1)]
    count = n - 1
    v = n.astype(np.longdouble)
    # Stirling with direct prefix under 64.
    w = np.longdouble
    s = (
        (v + w(".5")) * np.log(v)
        - v
        + np.log(w("6.283185307179586476925286766559")) / 2
    )
    s += 1 / (12 * v) - 1 / (360 * v**3) + 1 / (1260 * v**5) - 1 / (1680 * v**7)
    size = min(a, 64)
    s[-size:] = np.cumsum(np.log(np.arange(1, size + 1, dtype=w)))[::-1]
    add = w(0)
    for p in primes(a).tolist():
        h = int(len(n) - np.searchsorted(n[::-1], p * p))
        k = n[:h] // p
        i = np.where(k <= a, len(n) - k, x // k - 1)
        C = count[i] - count[1 - p]
        s[:h] -= s[i] - s[1 - p] + np.log(w(p)) * C
        count[:h] -= C
        power = p * p
        while power <= x:
            add += np.log(w(p))
            power *= p
    return int(count[0]), s[0] + add


def population(lo, hi):
    P = np.ones(hi - lo + 1, dtype=bool)
    L = np.zeros(len(P))
    for p in primes(isqrt(hi)).tolist():
        P[max(p * p - lo, -lo % p) :: p] = False
        j = p * p
        while j <= hi:
            if j >= lo:
                L[j - lo] = np.log(p)
            j *= p
    L[P] = np.log(lo + np.flatnonzero(P))
    return P, L


def score(y, Z, arc, label, mask):
    """For each condition give exact reversal group extrema and variance of the inner product."""
    values = np.vstack([y, Z])[:, mask]
    out = {}
    for name in ("arc", "residue", "trend"):
        if name != "trend":
            g = arc if name == "arc" else arc * 30 + label % 30
            q = g[mask]
            p = np.argsort(q, kind="stable")
            groups = q[p]
            starts = np.r_[0, np.flatnonzero(np.diff(groups)) + 1]
            sizes = np.diff(np.r_[starts, len(p)])
            X = values[:, p]
            X -= np.repeat(np.add.reduceat(X, starts, axis=1) / sizes, sizes, axis=1)
            t = np.arange(len(p)) - np.repeat(starts + (sizes - 1) / 2, sizes)
            j = np.arange(len(p)) - 2 * t.astype(float)
            assert np.array_equal(groups, groups[j.astype(int)])
        else:
            c = np.add.reduceat(X * t, starts, axis=1) / np.add.reduceat(t * t, starts)
            X -= np.repeat(c, sizes, axis=1) * t
        y = X[0]
        Z = X[1:]
        actual = np.add.reduceat(y * Z, starts, axis=1)
        # Reversing any subset of the cells preserves this projected subspace.
        rev = np.add.reduceat(y[j.astype(int)] * Z, starts, axis=1)
        out[name] = np.stack(
            [
                np.full(len(Z), y @ y),
                actual.sum(axis=1),
                (Z * Z).sum(axis=1),
                rev.sum(axis=1),
                np.minimum(actual, rev).sum(axis=1),
                np.maximum(actual, rev).sum(axis=1),
                ((rev - actual) ** 2 / 4).sum(axis=1),
            ]
        )
    return out


def mixed(r, prime):
    dims, pairs, chords = overlap(r)
    if dims[1] == 0:
        return {"dims": dims}
    assert dims[0] == 0 and r % 2
    cells = {}
    x = []
    for j, (a, t, b, u) in enumerate(pairs):
        assert a == 1 and b == 2
        for sign, key in [(1, (a, t <= 0, t % 30)), (-1, (b, u <= 0, u % 30))]:
            cells.setdefault(key, np.zeros(len(pairs)))[j] = sign
        x.append((t, u + 1))
    T = np.array(list(cells.values()))
    ordered = sorted(set(functools.reduce(operator.iadd, (list(row) for row in x), [])))
    A = np.zeros((len(ordered), len(x)))
    for i, (t, u) in enumerate(x):
        A[ordered.index(t), i] = 1
        A[ordered.index(u), i] = -1
    V = np.linalg.svd(T, full_matrices=True)[2][-len(chords) :].T
    assert np.max(abs(T @ V)) < 1e-10
    # Orientation in the phase cell turns every mixed edge into two distinct slots.
    assert all((u <= 0) != (t <= 0) for _, t, _, u in pairs)
    Q = np.linalg.qr(A @ V)[0]
    energy = []
    markers = []
    for side in range(4):
        rows = np.array(ordered) + 2 * r * side + r - 1
        v = prime[rows]
        # Arc and residue means can differ between origins. Project the same physical
        # vector after each chart's independent centring.
        strength = [np.linalg.norm(Q.T @ v) ** 2]
        for c in (1, 2):
            row = np.arange(len(prime) - 1)
            ids = (row // r) * 30 + (row + c) % 30
            weights = prime[c - 1 : c - 1 + len(row)]
            means = np.bincount(ids, weights) / np.bincount(ids)
            z = v - means[ids[rows - (c - 1)]]
            strength.append(np.linalg.norm(Q.T @ z) ** 2)
        energy.append(list(map(rounded, strength)))
        markers.append([ordered[k] for k, h in enumerate(v) if h])
    return {
        "dims": dims,
        "pairs": x,
        "chords": chords,
        "energy": energy,
        "positive": markers,
    }


def band(a, key, old):
    b = a + 6
    roots = np.array(
        [key[group]["panels"][f] for group in ("fixed", str(old)) for f in PANELS],
        dtype=float,
    )
    start = (2 * a - 1) ** 2
    end = (2 * b + 1) ** 2 + 1
    count, base = previous(start)
    p, L = population(start + 1, end)
    psi = np.cumsum(L, dtype=np.longdouble) + base
    count2, check = previous(end)
    assert count2 - count == sum(p.tolist()) and abs(check - psi[-1]) < 1e-5
    totals = {}
    witnesses = {}
    for r in range(a, b + 1):
        block = (2 * r - 1) ** 2
        m = 8 * r
        wave, steps = phase(block, m, roots)
        arc = np.arange(m) // r
        actual = p[block - start : block - start + m + 1] * np.log(
            block + np.arange(m + 1) + 1
        )
        if r % 2:
            witnesses[str(r)] = mixed(r, actual)
        for c in (1, 2):
            labels = block + np.arange(m) + c
            x = labels + 0.5
            y = np.asarray(
                (psi[labels - start - 1] - x + np.log(2 * pi) + np.log1p(-1 / x**2) / 2)
                / np.sqrt(x),
                dtype=float,
            ) - PREFIX[labels % 30] / np.sqrt(x)
            h = actual[c - 1 : c - 1 + m] - WHEEL[labels % 30]
            z = steps[:, c - 1 : c - 1 + m] * WHEEL[labels % 30]
            for f, t, F, mask in [
                ("cumulative", y, wave[:, c : c + m], labels > 0),
                ("prime", h, z, labels > 0),
                ("odd", h, z, labels % 2 == 1),
            ]:
                for control, Y in score(t, F, arc, labels, mask).items():
                    name = f"{c}/{f}/{control}"
                    totals[name] = totals.get(name, 0) + Y
    rows = {}
    for name, (u, v, w, j, lo, hi, var) in totals.items():
        rows[name] = [
            list(map(rounded, t))
            for t in ((2 * v - w) / u, (2 * j - w) / u, v, w, lo, hi, var, u)
        ]
    return {
        "counts": [count, count2],
        "psi": [float(base), float(check)],
        "closure": float(psi[-1] - check),
        "witnesses": witnesses,
        "scores": rows,
    }


def waves():
    key = json.loads((BASE / "wavekey.json").read_text())
    return {str(a): band(a, key, b) for a, b in [(7872, 5632), (8772, 6400)]}

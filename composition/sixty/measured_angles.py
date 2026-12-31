"""LX. Split angles, pre-logarithmic layers, and actual square-spiral fields."""

import functools
import json
import operator
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, pairwise
from math import atan2, gcd, isqrt, pi
from pathlib import Path

import numpy as np

from ..fiftyeight._horizons_waves import population
from ..fiftyfive.ulamfields import WHEEL
from ..fiftyseven.waveinside import phase
from ..lvii_pilot.gln import square
from .measured import SPLIT, save


def power(x, y, n):
    a, b = 1, 0
    for _ in range(n):
        a, b = x * a - y * b, y * a + x * b
    return a, b


def layers(K=24):
    marks = (2, 3, 5, 7, 11)
    labels = list(combinations(marks, 2))
    addressed = {}
    for A, B in combinations(labels, 2):

        def coeff(m, marks=A + B):
            prod = 1
            for p in marks:
                prod *= p - 1 if m % p == 0 else -1
            return prod

        row = tuple(coeff(k) for k in range(1, K + 1))
        addressed.setdefault(row, []).append((A[0] * A[1], B[0] * B[1]))
    assert len(addressed) == 35
    tail = Q(16 * K + 15, 225 * 16**K)
    result = {}
    for h in (0, 1):
        scaled = []
        for p, (u, v) in SPLIT.items():
            for j in range(1, 5):
                x, y = power(u, v, 8 * j)
                N = p ** (4 * j)
                assert x * x + y * y == N * N
                # x+iy is the marked eighth-power numerator.
                for s in (-1, 1):
                    if h == 0 and s == -1:
                        continue
                    a, b = (x, s * y) if h == 0 else (-s * y, x)
                    den = (16 * N) ** K
                    D = den
                    X, Y = 1, 0
                    kernel = []
                    for k in range(1, K + 1):
                        X, Y = a * X - b * Y, a * Y + b * X
                        D //= 16 * N
                        kernel.append(-X * D)
                    # Lower endpoints in 2^-160 ticks prevent rounding loss.
                    S = 2**160
                    for row, board in addressed.items():
                        num = sum(
                            c * z * S // (k * den)
                            for k, (c, z) in enumerate(
                                zip(row, kernel, strict=True), start=1
                            )
                        )
                        scaled.append((num, [p, j, s, *board[0]]))
        scaled.sort()
        gap, x, y = min((b[0] - a[0], a[1], b[1]) for a, b in pairwise(scaled))
        m = Q(gap, S)
        lo, hi = m - 2 * tail - Q(K, S), m + 2 * tail + Q(K, S)
        assert lo > 0
        bits = next(b for b in range(1, 160) if Q(2, 2**b) < lo)
        assert Q(2, 2 ** (bits - 1)) > hi
        result[str(h)] = {
            "classes": len(scaled),
            "bits": bits,
            "gap": [float(lo), float(hi)],
            "pair": [x, y],
        }
    return {
        "order": K,
        "tail": str(tail),
        "classes": list(addressed.values()),
        "origins": result,
    }


def census():
    cap = 10**6
    primes = np.ones(cap + 1, dtype=bool)
    for k in range(2, 1001):
        if primes[k]:
            primes[k * k :: k] = False
    turns = []
    signs = Counter()
    for u in range(2, 1001):
        for v in range(1, min(u - 1, isqrt(cap - u * u)) + 1):
            p = u * u + v * v
            if primes[p]:
                X, Y = power(u, v, 8)
                cos2 = X * X - Y * Y
                cos4 = cos2 * cos2 - 4 * X * X * Y * Y
                assert X * Y * cos2 * cos4
                k = min(p % 24, -p % 24)
                word = 4 * int(X < 0) + 2 * int(cos2 < 0) + int(cos4 < 0)
                signs[k, word] += 1
                turns.append([k, abs(atan2(Y, X)) / pi])
    assert len(turns) == 39175 == sum(primes[5::4].tolist())
    W, x = np.array(turns).T
    # x=2a uniform on the folded interval. Either endpoint ordering gives the same J.
    m = {}
    for k in (2, 4, 8):
        cuts = x > 1 - 1 / (2 * k - 1)
        assert np.min(np.abs(x - (1 - 1 / (2 * k - 1)))) > 1e-11
        visits = x[None, :] * np.arange(1, k + 1)[:, None] % 1
        Y = np.sort(visits, axis=0)
        assert min(Y.min(), (1 - Y).min(), np.diff(Y, axis=0).min()) > 1e-11
        J = visits.argmin(axis=0) + visits.argmax(axis=0) + 2
        nearest = np.minimum(Y[0], 1 - Y[-1])
        threshold = 1 / (2 * k - 1)
        assert np.min(np.abs(nearest - threshold)) > 1e-11
        limit = []
        for h in (0, threshold):
            limit.append(
                [
                    sum(
                        max(0, 1 - (u + v) * h) / (u * v)
                        for u in range(1, k + 1)
                        for v in [j - u]
                        if 1 <= v <= k and gcd(u, v) == 1
                    )
                    for j in range(k + 1, 2 * k + 1)
                ]
            )
        rows = {}
        for addr in [0, 1, 5, 7, 11]:
            keep = (W > 0) if addr == 0 else (W == addr)
            rows[addr] = {
                "population": int(keep.sum()),
                "coexist": int((keep & cuts).sum()),
                "first": [
                    [
                        int((keep & (J == j) & (nearest > h)).sum())
                        for j in range(k + 1, 2 * k + 1)
                    ]
                    for h in (0, threshold)
                ],
            }
        m[k] = {"limit": limit, "census": rows}
    return {
        "returns": m,
        "signs": {k: [signs[k, j] for j in range(8)] for k in (1, 5, 7, 11)},
    }


def kernel(r, origin):
    graph = square.graph(r, origin)
    pairs = graph["pairs"]
    for u, v in pairs:
        assert square.normal(r, u) == square.normal(r, v)
        assert square.parity(r, u) != square.parity(r, v)
    ticks = sorted(functools.reduce(operator.iadd, (list(pair) for pair in pairs), []))
    M = np.zeros((len(ticks), len(graph["chords"])))
    for i, walk in enumerate(graph["paths"]):
        for k, sign in walk:
            a, b = pairs[k]
            M[ticks.index(a), i] += sign
            M[ticks.index(b), i] -= sign
    for group in range(60):
        assert np.all(M[[square.cell(t) == group for t in ticks]].sum(axis=0) == 0)
    return np.array(ticks, dtype=int) + r - 1, np.linalg.qr(M)[0], len(pairs)


def centre(A, mask, cell):
    keys = cell[mask]
    V = A[:, mask].copy()
    counts = np.bincount(keys)
    for row in V:
        row -= np.bincount(keys, row)[keys] / counts[keys]
    return V @ V.T


def stable(labels, roots):
    # Recalculate wave steps only on the displaced angle pairs, using
    # a short logarithmic increment in extended precision.
    u = labels.astype(np.longdouble) - 0.5
    L = np.log(u)
    d = np.log1p(1 / u)
    w = roots.astype(np.longdouble)[:, :, None]
    rate = 0.5 + 1j * w
    diff = np.exp(rate * L) * np.expm1(rate * d)
    return ((-2 * diff / rate).real.sum(axis=1) * WHEEL[labels % 30]).astype(float)


def inherited():
    graph = square.graph(180, 0)
    moments = []
    for path in graph["paths"]:
        r = [
            sum(
                sign * (graph["pairs"][j][0] ** k - graph["pairs"][j][1] ** k)
                for j, sign in path
            )
            for k in (0, 1, 2)
        ]
        moments.append(r)
        for k in range(1, 31):
            assert all(
                WHEEL[(t * k + 1) % 30] == 3.75 and WHEEL[(t * k + 2) % 30] == 0
                for j, _ in path
                for t in graph["pairs"][j]
            )
    assert moments == [[0, 0, 9000], [0, 30, 36900]]
    return moments


def window(center, key):
    saved = json.loads(Path("artifacts/campaign57/wavekey.json").read_text())
    roots = np.array(
        [
            saved[group]["panels"][f]
            for group in ("fixed", str(key))
            for f in ("zero", "translated", "next")
        ],
        dtype=float,
    )
    results = {}
    for r in range(center - 3, center + 4):
        t = np.arange(1 - r, r + 1)
        n = 8 * r
        b = (2 * r - 1) ** 2
        P, _ = population(b + 1, b + n + 1)
        _, steps = phase(b, n, roots)
        for c in (1, 2):
            N = b + c + np.arange(n)
            y = P[c - 1 : c - 1 + n] * np.log(N) - WHEEL[N % 30]
            z = steps[:, c - 1 : c - 1 + n] * WHEEL[N % 30]
            A = np.vstack([y, z])
            groups = np.arange(n) // r * 30 + N % 30
            for odd in (False, True):
                ix, Q, hits = kernel(r, c if odd else 0)
                H = 0
                check = 0
                for s in range(4):
                    labels = N[2 * s * r : 2 * (s + 1) * r]
                    assert np.array_equal(labels, c + 4 * r * r + (2 * s - 3) * r + t)
                    Y = A[:, 2 * s * r + ix] @ Q
                    H += Y @ Y.T
                    V = np.vstack((Y[0], stable(labels[ix], roots) @ Q))
                    check += V @ V.T
                gram = centre(A, (N % 2 == 1) if odd else N > 0, groups)
                name = f"{c}/" + ("odd" if odd else "all")
                row = results.setdefault(
                    name,
                    {
                        "gram": np.zeros_like(H),
                        "lost": np.zeros_like(H),
                        "stable_raw": np.zeros_like(H),
                        "per_side": [],
                        "pairs": 0,
                    },
                )
                row["gram"] += gram
                row["lost"] += H
                row["stable_raw"] += check
                row["per_side"].append(Q.shape[1])
                row["pairs"] += hits
    for row in results.values():
        G, H = row.pop("gram"), row.pop("lost")

        def clean(v):
            return [float(f"{k:.9g}") for k in v]

        row.update(
            energy=clean(G.diagonal()),
            hidden=clean(H.diagonal()),
            covariance=clean(G[0, 1:]),
            hidden_covariance=clean(H[0, 1:]),
        )
        row.update(
            gain=clean((2 * G[0, 1:] - G.diagonal()[1:]) / G[0, 0]),
            hidden_gain=clean((2 * H[0, 1:] - H.diagonal()[1:]) / G[0, 0]),
        )
        C = row.pop("stable_raw")
        row.update(
            stable_energy=clean(C.diagonal()),
            stable_gain=clean((2 * C[0, 1:] - C.diagonal()[1:]) / G[0, 0]),
        )
        row["relative_step_discrepancy"] = clean(
            abs(H.diagonal() - C.diagonal()) / np.maximum(C.diagonal(), 1e-30)
        )
        assert np.linalg.eigvalsh(G - H).min() > -1e-6
    assert min(results[f"{c}/all"]["per_side"][3] for c in (1, 2)) >= 2
    assert sum(results["2/odd"]["per_side"]) == 0
    return results


if __name__ == "__main__":
    save(
        {
            "moments": inherited(),
            "log_board": layers(),
            "angles": census(),
            "windows": {10980: window(10980, 5632), 12060: window(12060, 6400)},
        }
    )

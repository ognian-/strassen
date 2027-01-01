"""Normalized one-sided coefficient enclosures on the real nine-site experiment."""

import argparse
import json
from itertools import combinations
from math import ceil, floor, prod
from pathlib import Path

from mpmath.ctx_iv import MPIntervalContext

from composition.fiftynine.poles import base, change, det, total
from composition.fiftyseven.contextdate import LINES

SITE = "abcdefghi"
PAIRS = ("01", "02", "12", "03", "13", "23")
SCALE = 10**12
POWER = 42


def val(x):
    return float(x.mid)


def enclosure(x):
    lo = floor(float(x.a) * SCALE) - 2
    hi = ceil(float(x.b) * SCALE) + 2
    assert lo < x * SCALE < hi
    return [lo, hi]


def upper(seq):
    # Simultaneous integer upper bound.
    items = list(seq)
    bound = ceil(max(float(abs(x).b) for x in items)) + 1
    assert all(abs(x) < bound for x in items)
    return bound


def chart(iv, ledger):
    P, V, targets = base(iv)
    i = iv.mpc(0, 1)

    def conj(x):
        return iv.mpc(x.real, -x.imag)

    def xy(x):
        return iv.mpc(*x[1:])

    x = list(map(xy, P))
    v = list(map(xy, V))
    a = [1 / (z * z) + z / 2 for z in x]
    eps = iv.mpf([-1, 1]) / 2**POWER
    U = iv.mpf([-4096, 4096])
    U = iv.mpc(U, U)
    d = []
    for j in range(9):
        X = x[j]
        s = a[j]
        assert 0 in abs(conj(v[j]) + s * v[j] - 1 - 2 * i)
        w = v[j] + U * eps
        assert 0 not in abs(X + w * eps)
        g = 1 / (X * X * (X + w * eps)) - iv.mpf(1) / 4
        b = g * w * w
        y = (conj(s) * b - conj(b)) / (s.real * s.real + s.imag * s.imag - 1)
        assert abs(y) < 4096
        lip = abs(eps * (2 * w * g - eps * w * w / (X * X * (X + w * eps) ** 2))) / abs(
            abs(s) - 1
        )
        assert lip < iv.mpf(1) / 2
        d.append(y)
    W = [(0, t.real, t.imag) for t in d]
    v1 = [v[j] + d[j] * eps for j in range(9)]
    V1 = [(0, t.real, t.imag) for t in v1]
    z = [1 / w for w in x]
    u = [-v1[j] * z[j] / (x[j] + eps * v1[j]) for j in range(9)]
    assert all(
        0 not in abs(X + eps * w - Y - eps * q)
        for (X, w), (Y, q) in combinations(zip(x, v1, strict=True), 2)
    )
    D1 = []
    for j in range(9):
        lam = z[j] * z[j] / prod(z[j] - y for h, y in enumerate(z) if j != h)
        t = u[j] / z[j]
        diff = [(u[j] - u[h]) / (z[j] - y) for h, y in enumerate(z) if h != j]
        rel = iv.mpc(0, 0)
        for t0 in diff:
            rel = (rel - t0) / (1 + eps * t0)
        row = []
        for a, b in ((a, b) for a in range(3) for b in range(3)):
            sec = rel
            for y in [t] * (a + 2) + [conj(t)] * b:
                sec = sec + y + eps * sec * y
            row.append(lam * z[j] ** a * conj(z[j]) ** b * sec)
        D1.append(row)
    g = [[iv.mpc(*y) for y in t] for t in targets]
    E = [
        [sum(g[j][k] * D1[l][k] for k in range(9)) / 2 for l in range(9)]
        for j in range(9)
    ]
    L = upper(sum(map(abs, row)) for row in E)
    G = upper(t for row in g for t in row)
    assert 2 * L < 2**POWER
    tail = iv.mpf([-1, 1]) * L**2 * G / (2**POWER - L)
    err = iv.mpc(tail, tail)
    dg = [
        [-sum(E[h][k] * g[k][l] for k in range(9)) + err for l in range(9)]
        for h in range(9)
    ]
    ledger["neumann"] = [L, G, enclosure(tail)]
    return eps, [P, V, W, V1], g, [q + [-i * t for t in q] for q in dg]


def area(P, V):
    return det(*P), sum(det(*change(P, i, v)) for i, v in enumerate(V))


def double(P, V):
    return sum(
        det(*change(change(P, i, V[i]), j, V[j])) for i, j in combinations(range(3), 2)
    )


def source(iv, ledger):
    eps, J, G, H = chart(iv, ledger)

    def f(q):
        return iv.mpf(q.numerator) / q.denominator

    pairs = {key: tuple(f(q) for q in total(*map(int, key))) for key in PAIRS}
    F = [
        [
            [
                (u * g.real + w * g.imag, u * b.real + w * b.imag)
                for g, b in zip(G[j], H[j], strict=True)
            ]
            for u, w in pairs.values()
        ]
        for j in range(9)
    ]
    # Uniform fallback through any independent, possibly padded set.
    chart1 = [
        (1, x + eps * dx, y + eps * dy)
        for (_, x, y), (_, dx, dy) in zip(J[0], J[3], strict=True)
    ]
    assert all(abs(y) < 5 for row in chart1 for y in row)
    assert all(
        abs(z + eps * t) < 32
        for A, B in zip(G, H, strict=True)
        for z, t in zip(A, B, strict=True)
    )
    for ids in combinations(range(9), 3):
        if "".join(SITE[x] for x in ids) in LINES:
            continue
        assert abs(det(*(chart1[i] for i in ids))) > iv.mpf(1) / 128
    for line in LINES:
        a = [SITE.index(s) for s in line]
        P, V, W, V1 = [[M[j] for j in a] for M in J]
        z, d = area(P, V)
        assert 0 in z and 0 not in d
        d2 = sum(det(*change(P, i, t)) for i, t in enumerate(W)) + double(P, V1)
        assert 0 not in d + eps * d2

        def numer(h, j, P=P, V1=V1):
            T = change(P, j, J[0][h])
            R = change(V1, j, J[3][h])
            base, linear = area(T, R)
            return base, linear + eps * double(T, R)

        A = {h: [numer(h, j) for j in range(3)] for h in range(9) if h not in a}
        ref = A[min(A)]
        alpha = {h: row[0][0] / d for h, row in A.items()}
        beta = [a0 / ref[0][0] for a0, _ in ref]
        norm1 = upper(y for row in A.values() for _, y in row)
        norm0 = upper(x for row in A.values() for x, _ in row)
        sec = upper(y for h in a for q in F[h] for _, y in q)
        denominator = abs(d + eps * d2)
        u = upper([3 * norm0 * 128 / abs(d)])
        bound = upper([(3 * (norm0 * sec + norm1 * 128) + u * abs(d2)) / denominator])
        correction = 2 * (bound + 128)
        ledger["lines"][line] = {
            "area": [enclosure(d), enclosure(d2)],
            "alpha": {SITE[h]: enclosure(v) for h, v in alpha.items()},
            "beta": list(map(enclosure, beta)),
            "bounds": [norm0, norm1, sec, u, bound, correction],
        }
        for hit in "-" + line:
            masks = list(PAIRS) if hit != "-" else ["01"]
            candidates = {}
            for p, pair in enumerate(masks):
                t = [F[j][p if SITE[j] == hit else 0] for j in a]
                for col in range(18):
                    candidates[pair, col] = sum(
                        beta[k] * t[k][col][0] for k in range(3)
                    )
            for phase in (3, 4):
                eligible = [m for m in candidates if int(m[0][1]) < phase]
                peak = max(eligible, key=lambda m: abs(val(candidates[m])))
                winners = [
                    m
                    for m in eligible
                    if 0 in abs(candidates[m]) - abs(candidates[peak])
                ]
                assert (
                    len(winners) == 1
                    if hit != "-"
                    else {k for _, k in winners} == {4, 8, 13, 17}
                )
                top = abs(candidates[peak])
                gap = top - max(
                    (abs(candidates[m]) for m in eligible if m not in winners),
                    key=lambda t: float(t.b),
                )
                assert gap > 0
                rows = {}
                for h, cf in A.items():
                    slopes = []
                    for pair, col in winners:
                        f = [
                            F[j][PAIRS.index(pair) if SITE[j] == hit else 0][col]
                            for j in a
                        ]
                        R = alpha[h] * candidates[pair, col]
                        delta = (
                            sum(
                                cf[k][0] * f[k][1]
                                + cf[k][1] * (f[k][0] + eps * f[k][1])
                                for k in range(3)
                            )
                            - d2 * R
                        ) / (d + eps * d2)
                        g = G[h][col] + eps * H[h][col]
                        s = 1 if R > 0 else -1
                        assert s * R > iv.mpf(1) / 100
                        v = s * 5 * (delta - g.real - g.imag) / 4
                        w = s * 5 * (3 * delta + g.real - 3 * g.imag) / 44
                        slopes.append(
                            [
                                pair,
                                col,
                                enclosure(R),
                                enclosure(delta),
                                enclosure(v),
                                enclosure(w),
                            ]
                        )
                    rows[SITE[h]] = {
                        "gap": enclosure(gap * abs(alpha[h])),
                        "slopes": slopes,
                    }
                ledger["choices"][str(phase) + line + hit] = rows
    ledger["targets"] = {
        SITE[h]: [[enclosure(z.real), enclosure(z.imag)] for z in G[h]]
        for h in range(9)
    }


def run():
    iv = MPIntervalContext()
    iv.dps = 44
    ledger = {"lines": {}, "choices": {}, "power": POWER, "denominator": SCALE}
    source(iv, ledger)
    return ledger


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, separators=(",", ":")) + "\n")

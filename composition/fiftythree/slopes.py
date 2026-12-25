"""Exact local derivative and event certificates at the Fox-H price ties."""

import json
from fractions import Fraction as Q
from itertools import combinations

from ._fox import bank, dot
from .foxfaces import formula


def rounded(v):
    assert isinstance(v, Q)
    return int(v * 10**21)


def envelope(D, L):
    # On a side of the infinity ball all affine quotients have a common
    # positive denominator. Test endpoints and positive-parameter crossings.
    out = []
    for a in range(2):
        for s in (-1, 1):
            E = {Q(-1), Q(1)}
            for f, g in combinations(L, 2):
                k = f[1 - a] - g[1 - a]
                if not k:
                    continue
                h = -s * (f[a] - g[a]) / k
                if -1 < h < 1:
                    E.add(h)
            for h in sorted(E):
                x, y = (Q(s), h) if a == 0 else (h, Q(s))
                t = [p * x + q * y for p, q in L]
                z = 1 + D[0] * x + D[1] * y
                assert z > 0
                out.append(
                    (max(t) / z, [j for j, k in enumerate(t) if k == max(t)], (x, y))
                )
    return min(out)


def slopes(record, cases):
    K, A, _ = bank()
    m = len(K)
    H = {j - m: tuple(map(int, f)) for j, f in enumerate(K + A)}
    U = tuple(map(int, record["point"]))
    S = record["tied"]
    W = set(record["higher"])
    assert len(S) == 3 and S[0] == -7 and not W.intersection(S)
    for ban, _, survivors in cases:
        _, F, _, _ = formula(set(ban))
        assert F - W == set(survivors) and set(S[1:]) <= F - W
    values = {j: dot(f, U) for j, f in H.items()}
    T = -10
    assert min(values, key=values.get) == T and all(values[i] < 0 for i in S)
    top = -values[T]
    M = -values[S[0]]
    assert max(abs(x) for j, x in values.items() if j != T) < top
    assert M > 0 and {j for j, x in values.items() if abs(x) == M} == set(S)
    G = {j for j, x in values.items() if abs(x) > M}
    assert W == {j for j in G if j >= 0} and len(G - W) == 4
    # Keep every success ahead of each tie, each tie ahead of the
    # absolute values below it and the same top for every bank and loss.
    guards = []

    def add(i, j, s):
        u = 1 if values[i] > 0 else -1
        z = u * values[i] - s * values[j]
        b = sum(abs(u * H[i][k] - s * H[j][k]) for k in (1, 2))
        assert z > 0
        if b:
            guards.append((Q(z, b * U[0]), [i, j, s]))

    for j in H:
        if j == T:
            continue
        for s in (-1, 1):
            add(T, j, s)
    for i in S:
        for j in G:
            add(j, i, -1)
        for j in set(H) - G - set(S):
            for s in (-1, 1):
                add(i, j, s)
    for u in U[1:]:
        guards.extend([(Q(u, U[0]), []), (1 - Q(u, U[0]), [])])
    r, binding = min(guards)
    assert r > 0
    d = tuple(Q(-z * U[0], top) for z in H[T][1:])
    slopes = [
        tuple(Q((-H[i][k] * top + M * H[T][k]) * U[0], top * top) for k in (1, 2))
        for i in S
    ]
    # The maximum over three active readings. Check all three deletions.
    z, h, q = envelope((0, 0), slopes)
    assert z > 0 and len(h) == 2
    miss = []
    for i, j in enumerate(S):
        k, _, _ = envelope((0, 0), slopes[:i] + slopes[i + 1 :])
        assert k < 0
        miss.append(rounded(k))
    p, t, v = envelope(tuple(r * a for a in d), slopes)
    assert p > 0
    # The minimizing direction is the same at every intermediate radius.
    assert h == t and q == v
    return {
        "level": record["level"],
        "guards": len(guards),
        "radius": rounded(r),
        "binding": binding,
        "tie": S,
        "first": rounded(z),
        "withheld": miss,
        "side": [S[i] for i in h],
        "direction": list(map(rounded, q)),
        "endpoint": rounded(p),
        "gain": rounded(p * r),
    }


def run(times, inputs):
    f = json.loads((inputs / "foxfaces.json").read_text())
    return [slopes(item, f["cases"][str(item["level"])]) for item in f["active"]]

"""Exact onset and factorial-ceiling witnesses using the original seam geometry."""

import argparse
import json
from itertools import product
from pathlib import Path

from ..fiftynine.ringshift import solve
from .north_scale import site


def vp(x):
    assert x > 0
    return 0 if x % 5 else 1 + vp(x // 5)


def threshold(p):
    n = s = 0
    while s < p:
        n += 5
        s += vp(n)
    return n


def union(S):
    return tuple(sorted({site(r, i, c) for r, i, _ in S for c in (0, 4)}))


def chart(a, p):
    k = threshold(p) // 5
    S = [(5 * j + a, 2, 0 if j <= k else 4) for j in range(1, 2 * k + 1)]
    zeros = (
        [(1, 1, 0), (1, 3, 0), (2, 0, 4)]
        if a == 1
        else [(1, 4, 0), (2, 3, 0), (4, 0, 4)]
    )
    S.extend((5 * j + r, i, c) for r, i, c in zeros for j in range(1, k + 1))
    assert len({(r, c) for r, i, c in S}) == len({r for r, i, c in S})
    V = tuple(site(*z) for z in S)
    d = solve(V, p)
    e = solve(union(S), p)
    assert len(V) == 5 * k and 0 <= d <= e <= 5 * k - 1
    return [d, e]


def earliest(p):
    J = [(5 * j + 1, i, 0) for i in (1, 2, 3) for j in range(1, p + 1)]
    J.extend((5 * j + 2, 0, 0) for j in range(1, p))
    if p > 1:
        J.append((9, 4, 0))
    assert max(r for r, i, c in J) == 5 * p + 1
    assert solve(union(J), p) == chart(1, p)[0] == 5 * p - 1
    return [p, 5 * p - 3, 10 * p - 3]


def no_units():
    # Physical case at four digits. Each zero outside residue 1
    # can be combined by the residue projectors independently.
    pattern = {
        6: (1, [0, 1, 4]),
        7: (2, [0, 1, 3, 4]),
        8: (0, [0, 1, 3]),
        9: (0, [0, 4]),
        10: (4, [2, 3]),
        11: (2, [1]),
        12: (4, [1, 3]),
        13: (4, [0, 3]),
        14: (1, [0]),
    }
    S = [(r, i, c) for r, (c, I) in pattern.items() for i in I]
    assert solve(tuple(site(*z) for z in S), 4) == 19
    assert {r for r, i, c in S if any(site(r, i, h)[0] % 5 == 1 for h in (0, 4))} == {
        7,
        10,
        12,
    }
    for V in product(range(5), repeat=3):
        cut = dict(zip((7, 10, 12), V, strict=True))
        assert solve(tuple(site(r, i, cut.get(r, c)) for r, i, c in S), 4) >= 0
    J = [(5, 1, 0), (5, 2, 0)]
    J.extend(
        (r, i, 0)
        for r in range(6, 14)
        if r % 5
        for i in (0, 1, 3, 4)
        if all(site(r, i, c)[0] % 5 != 1 for c in (0, 4))
    )
    assert solve(union(J), 4) == 19
    # Necessary zero positions under no unit markers.
    cuts = []
    for n, b in [(8, 2), (9, 0), (9, 3)]:
        Q = {}
        for r, i, c in product(range(5, n + 5), (0, 1, 3, 4), range(5)):
            u = site(r, i, c)[0] % 25
            if u % 5 == b:
                Q.setdefault(u, []).append([r, i, c])
        assert len(Q) == 4
        cuts.append([n, b, sorted(Q.items())])
    return {"each": S, "joint": J, "bottlenecks": cuts}


def deep(p):
    q = (p - 1) // 3
    k = threshold(p) // 5

    def boundary(h):
        return h - 1 + sum(vp(i) for i in range(1, h))

    h = max(i for i in range(1, k + 1) if boundary(i) <= 3 * q)
    extra = 3 * q - boundary(h)
    assert h >= k - 2 and 0 <= extra <= vp(h)
    j0 = max(range(1, h), key=vp)
    targets = [
        [
            a + 5 * (j * 5**extra if a == 1 and j == j0 else j)
            for j in range(h if a == 1 else k)
        ]
        for a in range(5)
    ]
    n = 4 * k + h
    M = 5
    while M <= max(max(row) for row in targets):
        M *= 5
    assert 5**q >= M
    A = (5**q, 2, 0)
    # Choose one physical zero above each target by lifting its
    # residue by hand. Avoid repeated ring addresses for all shifts.
    types = [(1, 0, 4), (1, 3, 0), (3, 0, 4), (1, 4, 0), (1, 1, 0)]
    used = set()
    S = []
    for a, (r, i, c) in enumerate(types):
        for z in targets[a]:
            if z == 1:
                continue
            u = r
            T = 5
            while T < M:
                w = [
                    v
                    for v in range(u, u + 5 * T, T)
                    if (site(v, i, c)[0] - z) % (5 * T) == 0
                ]
                assert len(w) == 1
                u = w[0]
                T *= 5
            while u < 5 or u in used:
                u += M
            used.add(u)
            S.append((u, i, c))
    W = tuple(site(*v) for v in S)
    assert len(used) == n - 1
    assert all(x % 5 != 1 or x in {t for t, _ in W} for x, y in union(S))
    X = site(*A)
    assert X[1] == 5 ** (3 * q)
    assert sorted(x % M for x, y in (*W, X)) == sorted(
        t for row in targets for t in row
    )
    den = [sum(vp(abs(x - z)) for z, y in (*W, X) if x != z) for x, _ in (*W, X)]
    assert den[-1] == 3 * q and max(den) < p
    V = union([A, *S])
    assert solve(W, p) == solve(V, 3 * q) == 0
    d = solve((*W, X), p)
    e = solve(V, p)
    assert d == n - 1 and d <= e <= 5 * k - 1
    return {
        "p": p,
        "degree": d,
        "common": e,
        "active": A,
        "zeros": S,
        "modulus": M,
        "movement": extra,
        "highest": max(den),
    }


def run():
    data = [[p, threshold(p) - 1, *chart(1, p), *chart(3, p)] for p in range(1, 16)]
    assert all(max(x[2], x[4]) == x[1] for x in data if x[0] != 13)
    assert data[12] == [13, 54, 53, 53, 53, 53]
    return {
        "early": [earliest(p) for p in range(1, 6)],
        "nonunit": no_units(),
        "charts": data,
        "high": [deep(p) for p in (13, 16, 21, 37, 76)],
    }


if __name__ == "__main__":
    cmd = argparse.ArgumentParser()
    cmd.add_argument("--out", type=Path, required=True)
    file = cmd.parse_args().out
    file.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")

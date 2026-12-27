"""Small edit deficits under projection, and a binary extension replay."""

from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyfour import opposite, unitcurve
from ..fiftythree import tradeoff

# Weights in units of 1/40 on (orientation, map) entries numbered 9*o+m.
TWO = (
    {0: 1, 4: 2, 5: 4, 15: 4, 31: 2, 32: 4, 36: 1},
    {0: 1, 6: 4, 13: 2, 14: 4, 22: 2, 23: 4, 36: 1},
)


def dual():
    tables = [tradeoff.panel(v) for v in [*opposite.maps(), *tradeoff.maps()[1:]]]
    fixed = []
    for _, g in tradeoff.orientations():
        I = [sum(((s >> i) & 1) << g[i] for i in range(4)) - 1 for s in range(1, 16)]
        I.extend(
            [15] + [16 + i for i in g] + [20 + tradeoff.change(j, g) for j in range(16)]
        )
        fixed.extend(np.array(tables)[:, I])
    reports = []
    for j, k in zip((3, 6, 9, 12), (0, 1, 1, 0)):
        v = sum(u * fixed[i] for i, u in TWO[k].items())
        assert v[:15].max() <= 40
        assert min(v[16:20] + v[15]) >= 160
        total = v[15] + v[23] + v[20 + j]
        assert total > 9 * 40
        reports.append([j, v.tolist(), int(total)])
    return reports


def rank2(matrix):
    a, b = matrix
    return int(bool(a)) + int(bool(b and b != a))


def long(X):
    # X is the local tensor as a 4 by 4 array of bits, columns ordered
    # (output,input). A side whose external arcs have been cancelled
    # is safe to use for substitution.
    a, b, c, d = X
    return rank2((a + 16 * c, b + 16 * d)), rank2((a + 16 * b, c + 16 * d))


def hubs():
    hist = Counter()
    for internal in range(5):
        for cells in combinations(range(16), internal):
            X = [1, 2, 4, 8]
            for i in cells:
                X[i % 4] ^= 1 << (i // 4)
            r = tradeoff.rank(np.array([[(v >> i) & 1 for i in range(4)] for v in X]))
            a, b = long(X)
            v = sum(i % 5 == 0 for i in cells)
            for out in range(5 - internal):
                for inc in range(5 - internal - out):
                    if internal + max(out, inc) <= 1:
                        continue
                    p = internal + out + inc
                    u = min(out, inc)
                    L = a if out < inc else b if out > inc else max(a, b)
                    delta = 7 * (L - u) + 6 * p - 24
                    if delta > 5:
                        continue
                    if v == 4 or v == p:
                        continue
                    assert r > L
                    assert 2 * (L - u + p) == 8
                    assert (p, u, L, delta) in [
                        (2, 0, 2, 2),
                        (3, 0, 1, 1),
                        (3, 1, 2, 1),
                        (4, 2, 2, 0),
                    ]
                    hist[f"{p}/{u}/{L}/{delta}"] += 1
    return hist


def masks(q, n):
    return [int(q >> i & 1) for i in range(n)]


def verify(line):
    W = np.array([masks(x >> 4, 4) for x in line[1::2]])
    N = np.array([masks(x & 15, 4) for x in line[1::2]])
    S = np.array([masks(x, 4) for x in line[::2]])
    T = np.kron(np.eye(4, dtype=int).reshape(4, 2, 2), np.eye(2, dtype=int))
    T[3, 0, 0] ^= 1
    assert np.array_equal(T, np.einsum("ia,ib,ic->abc", S, W, N) % 2)
    Q = np.array([masks(x, 7) for x in range(1, 128)])
    V = np.einsum("mi,ia,ib->mab", Q, S, W) % 2
    U = np.einsum("mi,ia,ib->mab", Q, S, N) % 2
    checks = []
    for c in range(4):
        x = Q[~np.delete(V, c ^ 2, axis=1).any(axis=(1, 2))]
        y = Q[~np.delete(U, c ^ 1, axis=1).any(axis=(1, 2))]
        J = np.einsum("mi,ni,ia->mna", x, y, S) % 2
        ok = ((J[:, :, c] == 1) & (J[:, :, c ^ 3] == 0)).sum()
        assert ok == 0
        checks.append([len(x), len(y)])
    return checks


def replay():
    with TemporaryDirectory() as d:
        path = Path(d) / "binary"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).with_name("_offtarget.cpp"),
                "-o",
                path,
            ]
        )
        data = [
            list(map(int, x.split()))
            for x in check_output([path], text=True).splitlines()
        ]
    controls = []
    for k, line in enumerate(data[:2], 3):
        assert len(line) == 2 * k and not any(line[1::2])
        assert line[::2] == [comb(8, k - z) * comb(56, z) for z in range(1, k + 1)]
        controls.append(line[::2])
    assert len(data) == 8 and not any(data[-1])
    four = [{"products": u, "extensions": verify(u)} for u in data[2:-2]]
    return {"trials": controls, "quotients_by_size": data[-2][7:12], "exterior": four}


def run(times, inputs):
    return {
        "local": hubs(),
        "dual": dual(),
        "projection": block_filters(),
        "small": replay(),
        "integral": unitcurve.controls(),
    }


def block_filters():
    # Tightness on each observation forces both projected image inclusions.
    tests = [*opposite.maps(), *tradeoff.maps()[1:]]
    perms = list(tradeoff.orientations())
    I = np.eye(2, dtype=int)
    keep = {(u, a, b) for u in range(1, 16) for a in range(4) for b in range(4)}
    for index in TWO[0]:
        q, k = divmod(index, 9)
        rev, g = perms[q]
        L, P, Q = tests[k]
        G = tradeoff.matrix(L, [tradeoff.ARCS[tradeoff.change(3, g)]])
        K = tradeoff.kernel((np.kron(I, P) @ G).T)
        J = tradeoff.kernel(G @ np.kron(I, Q))
        valid = set()
        for u, a, b in keep:
            M = sum(L[g[j]] for j in range(4) if (u >> j) & 1)
            w, n = (b, a) if rev else (a, b)
            W = np.array(masks(w, 2))[[g[0] >> 1, g[3] >> 1], None]
            N = np.array(masks(n, 2))[None, [g[0] & 1, g[3] & 1]]
            if (
                not ((K @ np.kron(W, P @ M)) % 2).any()
                and not ((J @ np.kron(N, M @ Q).T) % 2).any()
            ):
                valid.add((u, a, b))
        keep = valid
    T = np.eye(4, dtype=int)
    T[3, 0] ^= 1
    Y = sorted((u, a, b) for u, a, b in keep if a and b)
    M = np.array(
        [np.kron(masks(u, 4), np.kron(masks(v, 2), masks(w, 2))) for u, v, w in Y]
    )

    def span(X):
        return tradeoff.rank(X) == tradeoff.rank(np.vstack([X, T.flatten()]))

    assert span(M)
    forced = [j for j in range(1, 16) if not span(M[[u != j for u, a, b in Y]])]
    assert forced == [7, 11, 13], (Y, forced)
    return {"size": len(keep), "two_sided": Y, "forced": forced}

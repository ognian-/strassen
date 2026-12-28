"""LVI. All-frame binary tolls via the local Pareto tables."""

from collections import Counter
from functools import cache
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyfive.threeframes import common, dist, normalized, panels
from ..fiftyfour._writecost import bases, junction


def rows(m):
    return np.array([[v >> i & 1 for i in range(m)] for v in range(1 << m)])


R = rows(6)
DOT = R @ R.T % 2


def dominates(x, y):
    return all(a <= b for a, b in zip(x, y, strict=True))


@cache
def pareto(m):
    T, P, Q = bases(m)
    D = [set() for _ in T]
    D[0].add((0,) * (2 * (2**m - 1)))
    A = rows(m)[1:]
    W, N = A @ P % 2, A @ Q.transpose(0, 2, 1) % 2
    if m > 1:
        moves, J = junction(m)
        B = np.concatenate(
            [np.stack([W[:, :, j], N[:, :, i]], axis=1) for i, j in moves], axis=1
        ).reshape(len(P), -1, 2 * ((1 << m) - 1))
        while True:
            c = 0
            for i in range(1, len(D)):
                for j, k in enumerate(J[i]):
                    for a in list(D[k]):
                        z = tuple(B[i, j] + a)
                        if any(dominates(s, z) for s in D[i]):
                            continue
                        D[i] = {s for s in D[i] if not dominates(z, s)}
                        D[i].add(z)
                        c += 1
            if c == 0:
                break
    p, V = zip(*((j, s) for j, t in enumerate(D) for s in sorted(t)))
    starts = np.stack((W.sum(-1), N.sum(-1)), axis=1)
    return list(p), np.array(V).reshape(len(V), 2, -1), starts[list(p)]


def buildprofile(a):
    tables = []
    for W, N in normalized(a).values():
        m = len(W)
        _p, P, c = pareto(m)
        o = np.stack((W, N), axis=0)
        masks = (1 << np.arange(m)) @ ((o @ R.T % 2).transpose(0, 2, 1, 3))
        A = np.zeros((2, 64, 2**m - 1), dtype=int)
        for k, b in enumerate(masks):
            for h in b:
                A[k] += h[:, None] == np.arange(1, 2**m)
        D = np.einsum("lxa,kla->lkx", A, P - c)
        F = np.einsum("lxa,kla->lkx", A, P)
        tables.append((_p, F - D, F))
    return tables


def send(a):
    K = buildprofile(a)
    out = [str(len(K))]
    for p, c, F in K:
        out.append(str(max(p) + 1))
        for i in range(max(p) + 1):
            t = np.where(np.array(p) == i)[0]
            out.append(str(len(t)))
            for j in t:
                out.extend([" ".join(map(str, M[:, j].ravel())) for M in (c, F)])
    return "\n".join(out)


def exact(a, X):
    U = R[X]
    V = np.array(
        [R[np.where((DOT[X] == e[:, None]).all(0))[0][0]] for e in np.eye(6, dtype=int)]
    )
    assert np.array_equal(U @ V.T % 2, np.eye(6, dtype=int))
    witness = []
    for W, N in panels(a):
        W, N = W @ U.T % 2, N @ V.T % 2
        c, F, G = common(W, N, 0, 1)
        p, q = dist(W, N), dist(F, G)
        i = int(np.argmax(p - q - c))
        witness.append(list(map(int, (i, p[i], q[i], c[i]))))
    return sum(p - q - c for _, p, q, c in witness), witness


def run(times, inputs):
    result = []
    _, P, Q = bases(4)
    T = P.transpose(0, 2, 1)
    assert np.array_equal(
        (T @ Q.transpose(0, 2, 1)) % 2, np.broadcast_to(np.eye(4), T.shape)
    )
    gl = np.stack((T, Q), axis=1) @ (1 << np.arange(4))
    labels = list(combinations(range(6), 3))
    with TemporaryDirectory() as d:
        exe = Path(d) / "price"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).with_name("_commonmove.cpp"),
                "-o",
                exe,
            ]
        )
        data = " ".join(map(str, gl.ravel())) + "\n" + "\n".join(map(send, labels))
        lines = check_output([exe], input=data, text=True).splitlines()
    for a, l in zip(labels, lines, strict=True):
        src, dest, b, p, q, r, *X = map(int, l.split())
        v, cert = exact(a, X)
        assert v == b < 0
        result.append(
            {
                "triple": a,
                "source": src,
                "dest": dest,
                "best": b,
                "frames": [p, q, r],
                "frame": X,
                "witness": cert,
            }
        )
    return {
        "profiles": [sorted(Counter(pareto(m)[0]).items()) for m in range(1, 4)],
        "bills": result,
    }

"""LVI. Two terms constrained by one exterior vector after all leaf pivots."""

from functools import reduce
from itertools import combinations, product
from operator import xor
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np

from ..fiftyfive.offtarget import TWO, dual, masks
from ..fiftyfour import opposite
from ..fiftythree import tradeoff


def signatures():
    tests = [*opposite.maps(), *tradeoff.maps()[1:]]
    perms = list(tradeoff.orientations())

    def keep():
        # One projected row or column on the twist, or on one center.
        return {
            (s, k, w)
            for s in range(1, 16)
            for k in range(-1, 4)
            for w in range(1, 4 if k == -1 else 2)
        }

    W, N = keep(), keep()
    for j in TWO[0]:
        (rev, g), (L, P, Q) = perms[j // 9], tests[j % 9]
        for k in range(-1, 4):
            if k == -1:
                G = tradeoff.matrix(L, [tradeoff.ARCS[tradeoff.change(3, g)]])
                p = np.kron(np.eye(2, dtype=int), P)
                q = np.kron(np.eye(2, dtype=int), Q)
                K = tradeoff.kernel((p @ G).T)
                J = tradeoff.kernel(G @ q)
            else:
                p, q, D, V, G = center(L, P, Q, g[k])
                K = tradeoff.kernel((p @ G @ V).T)
                J = tradeoff.kernel(D @ G @ q)
            for s in range(1, 16):
                M = sum(L[g[b]] for b in range(4) if s >> b & 1)
                for w in range(1, 4 if k < 0 else 2):
                    A = N if rev else W
                    B = W if rev else N
                    x = (
                        np.ones((1, 1), dtype=int)
                        if k >= 0
                        else np.array(masks(w, 2))[[g[0] >> 1, g[3] >> 1], None]
                    )
                    y = (
                        np.ones((1, 1), dtype=int)
                        if k >= 0
                        else np.array(masks(w, 2))[None, [g[0] & 1, g[3] & 1]]
                    )
                    if ((K @ p @ np.kron(x, M)) % 2).any():
                        A.discard((s, k, w))
                    if ((np.kron(y, M) @ q @ J.T) % 2).any():
                        B.discard((s, k, w))
    return sorted(W), sorted(N)


def center(L, P, Q, c):
    A = tradeoff.kernel(L[c ^ 1].T)
    B = tradeoff.kernel(L[c ^ 2]).T
    A1 = tradeoff.kernel(tradeoff.kernel(P) @ A.T) @ A
    B1 = B @ tradeoff.kernel(tradeoff.kernel(Q.T) @ B).T
    return A1 % 2, B1 % 2, A % 2, B % 2, L[c]


def spaces(n):
    yield ()
    for i in range(1, n + 1):
        for L in combinations(range(1, 1 << n), i):
            if all(a ^ b > a and b ^ a > b for a, b in combinations(L, 2)):
                yield L


def profiles(n):
    for L, R in product(spaces(n), spaces(2 * n)):
        a, b = len(L), len(R)
        for x in range(1 << (a * b)):
            U = tuple(L) + (0,) * b
            V = tuple(
                reduce(xor, (R[j] for j in range(b) if x >> (b * i + j) & 1), 0)
                for i in range(a)
            ) + tuple(R)
            yield tuple(zip(U, V, strict=True))


def blocks(t):
    types = {(-1, ((2, 2), (3, t))): 0}
    groups = []
    for group in range(4):
        out = []
        m = 2 if group == 0 else 1
        for obs in profiles(m):
            if group == 3 and any(a or b & 1 for a, b in obs):
                continue
            row = []
            for a, b in obs:
                tag = (0, 1, 4, 2)[group]
                key = (tag, ((a, b % 2**m), (a, b >> m)))
                types.setdefault(key, len(types))
                row.append(types[key])
            out.append(row)
        groups.append(out)
    assert list(map(len, groups)) == [2825, 16, 16, 2]
    return types, groups


def raw():
    L, P, Q = tradeoff.maps()[0]
    I = np.eye(12, dtype=int)
    cols = [(P, Q, I, I, None)] + [center(L, P, Q, c) for c in range(4)]
    return L, cols


def piece(model, left, right, tag, factors):
    L, H = model
    p, q = H[max(0, tag)][left], H[max(0, tag)][right]
    if tag < 1:
        T = (
            np.kron(np.eye(2, dtype=int), p)
            @ tradeoff.matrix(L, [tradeoff.ARCS[3]] if tag else [], not tag)
            @ np.kron(np.eye(2, dtype=int), q)
        )
    else:
        T = p @ H[tag][4] @ q
    a = []
    b = []
    for s, (w, n) in zip((7, 11), factors, strict=True):
        M = sum(L[i] for i in range(4) if s >> i & 1)
        if tag < 1:
            a.append(np.kron(np.array(masks(w, 2))[:, None], p @ M))
            b.append(np.kron(np.array(masks(n, 2))[None, :], q))
        else:
            a.append(w * p @ M)
            b.append(n * q)
    return T % 2, np.hstack(a) % 2, np.vstack(b) % 2


def compress(T, U, V):
    # Schur update on the measured rank. Keep only the residual border.
    p, q = T.shape
    A = np.block([[T, U], [V, np.zeros((24, 24), dtype=int)]])
    ell = 0
    for i in range(q):
        rows = np.flatnonzero(A[ell:p, i])
        if len(rows):
            l = ell + rows[0]
            A[[ell, l]] = A[[l, ell]]
            X = np.flatnonzero(A[:, i])
            A[X[X != ell]] ^= A[ell]
            ell += 1

    def bits(B):
        return list(map(int, (B % 2) @ (1 << np.arange(B.shape[1]))))

    return bits(A[ell:p, q:]), bits(A[p:, :q].T), bits(A[p:, q:])


def assemble(t):
    model = raw()
    types, groups = blocks(t)
    rows = [str(len(types))]
    for key in types:
        for h, d in [(0, 3), (2, 1), (0, 1)]:
            A, B, Z = compress(*piece(model, h, d, *key))
            rows.append(" ".join(map(str, [len(A), len(B), *A, *B, *Z])))
    for out in groups:
        rows.append(str(len(out)))
        for row in out:
            rows.append(" ".join(map(str, [len(row), *row])))
    return "\n".join(rows) + "\n"


def run(times, inputs):
    w, n = signatures()
    assert [s for s, k, v in n if k < 0 and v != 3] == [7, 11, 11, 12]
    assert [k for s, k, v in w + n if s == 7 and k >= 0] == [0, 3] * 2
    assert [k for s, k, v in n if s == 11 and k >= 0] == [0, 1, 3]
    assert all(v == 40 for v in dual()[0][1][:15])
    outcomes = []
    with TemporaryDirectory() as d:
        path = Path(d) / "pairs"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).with_name("_leafprice.cpp"),
                "-o",
                path,
            ]
        )
        for t in (1, 2):
            start = perf_counter()
            score = check_output([path], text=True, input=assemble(t))
            rows = [list(map(int, l.split())) for l in score.splitlines()]
            assert sum(n for k, n in rows) == 1446400 and rows[-1][0] < 16
            outcomes.append(rows)
            times[str(t)] = perf_counter() - start
    return {"output": w, "input": n, "savings": outcomes}

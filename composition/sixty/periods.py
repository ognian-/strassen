"""Integral linking, crossing gates and a physical directed word."""

import argparse
import json
from collections import Counter
from itertools import combinations as choose
from itertools import pairwise, permutations, product
from math import prod
from pathlib import Path

import numpy as np
import sympy as sp

from ..context.irreducibility_check import cycles, parity, snf
from ..fiftynine import _edge as edge
from ..route_words import commutator, magnus
from .gates import EDGES

V = tuple(range(4))
PAIRS = list(choose(V, 2))
L = [((i, a), (j, b)) for i, j in PAIRS for a, b in product((-1, 1), repeat=2)]
W = [(t, j) for n in range(2, 5) for t in choose(V, n) for j in t[1:]]


def sign(x, k):
    return 2 * ((x >> k) & 1) - 1


def sweep(order):
    m = np.zeros((24, 32), dtype=int)
    for col, (x, y) in enumerate(EDGES):
        j = (y - x).bit_length() - 1
        for i in order:
            if i == j:
                break
            if sign(x, i) > 0:
                k, l = sorted(set(V) - {i, j})
                a, b = sign(x, k), sign(x, l)
                m[L.index(((k, a), (l, b))), col] += a * b * parity((k, l, i, j))
                x -= 1 << i
    return m


def dual():
    # Evaluate each positive gate on every dual square.
    m = np.zeros((24, 17), dtype=int)
    for r, ((k, a), (l, b)) in enumerate(L):
        i, j = sorted(set(V) - {k, l})
        for h, (t, w) in enumerate(W):
            if i in t and j in t and (k not in t or a > 0) and (l not in t or b > 0):
                m[r, h] = a * b * parity((k, l, i, j)) * (int(j == w) - int(i == w))
    return m


def signals():
    gate = np.zeros((17, 32), dtype=int)
    chars = np.zeros((32, 17), dtype=int)
    for r, (x, y) in enumerate(EDGES):
        i = (y - x).bit_length() - 1
        for c, (t, j) in enumerate(W):
            gate[c, r] = int(i == j and all(sign(y, h) > 0 for h in t))
            chars[r, c] = (int(i == j) - int(i == t[0])) * prod(
                sign(x, h) for h in t if i != h
            )
    return gate, chars


def counterpart():
    m = np.zeros((24, 17), dtype=int)
    for r, ((i, a), (j, b)) in enumerate(L):
        for c, (v, w) in enumerate(choose(V[1:], 2)):
            m[r, c] = int((i, j) in [(0, v), (v, w)]) - int((i, j) == (0, w))
        for t in (i, j):
            ref, *rest = sorted(set(V) - {t})
            for k, w in enumerate(rest):
                m[r, 3 + 2 * t + k] = (a if t == i else -b) * (
                    int(w in (i, j)) - int(ref in (i, j))
                )
        m[r, 11 + PAIRS.index((i, j))] = a * b
    return m


def flipedges(E, signs):
    return [t if h == 1 else t[::-1] for t, h in zip(E, signs, strict=True)]


def full():
    G, Q = signals()
    A = counterpart()
    DD = dual()
    observed = []
    expected = None
    for rev in [False, True]:
        LS = np.array([-1 if rev and i % 3 == 0 else 1 for i in range(24)])
        QS = np.array([-1 if rev and i % 2 else 1 for i in range(32)])
        li, lbas = cycles(flipedges(L, LS), rev)
        qi, qbas = cycles(flipedges(EDGES, QS), rev)
        U = np.array(lbas, dtype=int) * LS[:, None]
        T = np.array(qbas, dtype=int) * QS[:, None]
        for M, M0, idx, hist in [
            (U, A, li, {1: 6, 2: 8, 4: 3}),
            (T, Q, qi, {1: 3, 2: 8, 4: 6}),
        ]:
            assert np.array_equal(M @ (M[idx].T @ M0[idx]), M0)
            assert snf(sp.Matrix(M0[idx])) == hist
        assert np.array_equal(U @ (U[li].T @ DD[li]), DD)
        H = U.T @ sweep(V) @ T
        for perm in permutations(V):
            assert np.array_equal(U.T @ sweep(perm) @ T, H)
            assert np.array_equal(DD.T @ sweep(perm) @ T, G @ T)
        assert (
            abs(sp.Matrix(H).det(method="domain-ge"))
            == abs(sp.Matrix(G @ T).det(method="domain-ge"))
            == 1
        )
        assert np.all(np.abs(DD).sum(axis=0) == [4] * 14 + [3] * 3)
        info = A.T @ sweep(V) @ Q
        assert Counter(info.ravel().tolist()) == {0: 272, 4: 10, -4: 7}
        assert np.array_equal(info.T @ info, 16 * np.eye(17))
        ref = T @ np.array(sp.Matrix(G @ T).inv(), dtype=int)
        if expected is not None:
            assert np.array_equal(expected, ref)
        expected = ref
        observed.append(H.tolist())
    return {
        "pairing": observed,
        "gates": (G @ Q).tolist(),
        "L": DD.tolist(),
        "Q": expected.tolist(),
    }


def directed():
    G, _ = signals()
    walks = [[0, 1, 3, 2, 0], [0, 4, 5, 7, 6, 4, 0]]

    def record(w):
        chain = np.zeros(32, dtype=int)
        for i, j in pairwise(w):
            chain[EDGES.index(tuple(sorted((i, j))))] += 1 if j > i else -1
        return chain

    U, V = map(record, walks)
    assert np.array_equal((G @ U)[:6], (G @ V)[:6])
    assert G[W.index(((0, 1, 2), 1))] @ (V - U) == 1
    assert np.array_equal(G @ U, np.eye(17, dtype=int)[0])
    c = commutator((1,), (2,))
    assert magnus(c, 2) == {(): 1, (0, 1): 1, (1, 0): -1}
    assert not np.any(sum((1 if j > 0 else -1) * [U, V][abs(j) - 1] for j in c))
    pilot = edge.alphabet((1, 1, 1, 2))
    Z = tuple(x % 2 for x in pilot[1])
    assert (
        Z == tuple(x % 2 for x in pilot[-1]) == tuple(x % 2 for x in edge.times(Z, Z))
    )
    assert any(Z)
    M = edge.alphabet((1, 2, 0, 1))
    X = edge.times(M[1], M[-1])
    Y = edge.times(M[-1], M[1])
    assert edge.times(X, X) == edge.times(Y, Y) == edge.scale(edge.I, -4)
    assert edge.word((X, Y, X)) != edge.word((Y, X, Y))

    def probe(a):
        return [edge.smith(edge.word(t + a)) for t in [(X, Y), (Y, X)]]

    answers = [probe(p) for p in [(), (X,), (Y,), (X, Y), (M[1],), (M[-1],)]]
    assert all(l == r for l, r in answers[:3]) and all(l != r for l, r in answers[3:5])
    return {
        "readings": [(G @ u).tolist() for u in (U, V)],
        "pair": answers,
        "X": X,
        "Y": Y,
    }


def run():
    data = full()
    gate, _ = signals()
    mirror = np.zeros((32, 32), dtype=int)
    for i, (a, b) in enumerate(EDGES):
        u, v = a ^ 8, b ^ 8
        mirror[EDGES.index(tuple(sorted((u, v)))), i] = 1 if u < v else -1
    m = gate @ mirror @ np.array(data["Q"])
    assert np.all(m[:6, 6:] == 0) and np.array_equal(m @ m, np.eye(17))
    assert int(np.trace(m[6:, 6:])) == -7
    return {"link": data, "motion": directed(), "reflection": m.tolist()}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    args.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")

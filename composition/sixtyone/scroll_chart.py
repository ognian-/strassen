"""Cyclic chart recovered from the six exponents, with projective and graph normalizations."""

import argparse
import json
from itertools import combinations_with_replacement
from math import gcd
from pathlib import Path

from sympy import Matrix, eye

A = (19, 7, 13, 10, 28, 22)
D = 33


def lookup():
    # The first column fixes the cyclic order. Each other column is
    # determined independently by the minimal vanishing triples.
    tri = [
        u
        for u in combinations_with_replacement(range(6), 3)
        if not sum(A[i] for i in u) % D
    ]
    assert len(tri) == 6 and all(len(set(t)) <= 2 for t in tri)
    cols = []
    for j in range(6):
        (t,) = [u for u in tri if u.count(j) >= 2]
        cols.append([t.count(k) for k in range(6)])
    return Matrix(cols).T


def actions(B):
    # e_0 fixes a generator of the cyclic image. For each column
    # compare the projective phase to the corresponding power.
    labels = []
    for j in range(6):
        u = (A[j] * pow(A[0], -1, 33)) % 33
        r = [int((B[i, j] - u * B[i, 0]) % 33) for i in range(6)]
        assert len(set(r)) == 1
        labels.append([j, u, r[0]])
    assert gcd(33, *[int(B[i, 0] - B[5, 0]) for i in range(5)]) == 1
    return labels


def run():
    W = lookup()
    assert W == Matrix(
        [[2 * (i == j) + (j == (i + 1) % 5) for j in range(6)] for i in range(5)]
        + [[0, 0, 0, 0, 0, 3]]
    )
    assert W.det() == 99
    B = W.inv() * 33
    assert W * B == B * W == 33 * eye(6)
    assert all(x.is_Integer for x in B)
    assert all(sum(r) == 11 for r in B.tolist())
    d = Matrix([A]) * W / 33
    assert list(d) == [2, 1, 1, 1, 2, 2]
    pulls = []
    for t in range(1, 33):
        if not t % 3:
            continue
        C = Matrix([[t * i % 33 for i in A]])
        h = C * W / 33
        assert all(i.is_Integer and 1 <= i <= 2 for i in h)
        assert h * B == C
        pulls.append([t, list(map(int, C)), list(map(int, h))])
    assert len(pulls) == 22
    # Differentiate on the affine chart at the coordinate torus identity.
    J = Matrix(5, 5, lambda i, j: B[i, j] - B[5, j])
    assert J.det() == B.det() / 11 == 33**4
    old = W.copy()
    old[5, :] = Matrix([[0, 0, 0, 3, 0, 0]])
    assert old.det() == 0 and old * B != 33 * eye(6)
    shift = Matrix([[sum(B[:, j]) - 1 for j in range(6)]])
    L = shift + B[0, :] + B[4, :] + B[5, :]
    assert list(L) == [i - 1 for i in A]
    return {
        "W": W.tolist(),
        "power": B.tolist(),
        "torus": J.tolist(),
        "degree": J.det(),
        "old_terminal": (old * B)[5, :].tolist()[0],
        "projective": actions(B),
        "weights": pulls,
        "shifted": list(L),
        "complete_degree": 11 + sum(-min(B[:, i]) for i in range(6)),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", required=True, type=Path)
    cli.parse_args().out.write_text(
        json.dumps(run(), default=int, separators=(",", ":")) + "\n"
    )

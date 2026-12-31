"""Recover every real branch of the projected scalar tests without assuming rational roots."""

import json
from collections import Counter
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from . import _curve as c
from . import projective as pr

REQUIRES = ("cellpath", "projective")


def at_regular(T, S):
    w, W, anchor, scale = c.normalized(T, S)
    for x in range(2, 80):
        if not c.sample(scale, x) or not all(
            c.sample(p.numer, x) and c.sample(p.denom, x) for p in S
        ):
            continue
        Z = [[c.sample(p, x) for p in row] for row in W]
        if all(a * b for a, b in Z):
            break
    else:
        raise AssertionError

    def board(Z):
        return [
            [
                sum(
                    u * v * c.sign(a, b)
                    for u, a in zip(Z[i], divmod(w[i], 16), strict=True)
                    for v, b in zip(Z[j], divmod(w[j], 16), strict=True)
                )
                for j in range(4, 8)
            ]
            for i in range(4)
        ]

    A = board(Z)
    B = board([[b, -a] for a, b in Z])
    assert len({x for row in A for x in row}) == 1 and A[0][0]
    a, b = anchor
    assert abs(B[a][b - 4]) == abs(A[0][0])
    assert all(
        B[i][j] * B[a][b - 4] == B[i][b - 4] * B[a][j]
        for i, j in product(range(4), repeat=2)
    )
    return [x, w, Z, A[0][0], B]


def audit(R, records):
    selected = {id for _, d, dim, stage, G, I in records if dim >= 0 for id, _, _ in I}
    with TemporaryDirectory() as root:
        boards = {k: T for k, _, _, T in pr.panels(R, Path(root)) if k in selected}
    by = Counter()
    counts = Counter()
    classes = []
    cases = []
    visited = set()
    for i, d, dim, stage, eq, ids in records:
        for index, n, k in ids:
            assert R[index][:2] == [n, k] and index not in visited
            visited.add(index)
        outcome = "unit"
        if dim >= 0:
            basis = c.basis(d, eq)
            E = {pr.polynomial(n, boards[idx]) for idx, n, k in ids}
            assert len(E) == 1
            g = next(iter(E))
            assert g[0] == d and stage == len(g[2]) + 1
            if dim == 0:
                outcome, witness = c.impossible(basis)
                cases.append([i, outcome, witness])
            else:
                assert dim == 1
                seed, S, steps = c.sub(basis, d)
                outcome = "curve"
                tests = []
                for idx, n, k in ids:
                    assert n == 4
                    T = boards[idx]
                    generic, trials, nr = c.inspect(T, S)
                    for answers in [generic, *[t[-1] for t in trials]]:
                        if isinstance(answers, str):
                            assert answers in ("forbidden", "copy")
                        else:
                            assert not all(answers)
                    tests.append([idx, k, at_regular(T, S), generic, trials, nr])
                classes.append([i, seed, steps, list(map(str, S)), tests])
        counts[outcome] += 1
        for index, n, k in ids:
            by[n, k, outcome] += 1
    assert len(visited) == len(R)
    return {
        "types": dict(counts),
        "lists": [[*p, b] for p, b in sorted(by.items())],
        "finite": cases,
        "curves": classes,
    }


def run(times, inputs):
    R = json.loads((inputs / "cellpath.json").read_text())["remaining"]
    records = json.loads((inputs / "projective.json").read_text())["records"]
    return audit(R, records)

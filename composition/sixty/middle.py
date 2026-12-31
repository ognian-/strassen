"""LX. Two faults in the primitive middle coordinates, with raw parity trajectories."""

import argparse
import json
from itertools import combinations as choose
from math import comb
from pathlib import Path

import numpy as np

from ..context.irreducibility_check import mask
from ..fiftynine.middle import diagrams

PANEL = [*range(1, 9), 19, *range(21, 31)]
SPARES = [2, 6, 9, 18, 21, 26]


def trajectory(order, state):
    offset = 0
    for pos, i in enumerate(order):
        if i in state:
            offset = 3 * offset + 2**pos
    scale = 3 ** len(state)
    den = 1 << len(order)
    start = (-offset * pow(scale, -1, den)) % den
    for v in (start, start + den):
        u = v
        for i in order:
            assert u % 2 == int(i in state)
            u = (3 * u + 1) // 2 if u % 2 else u // 2
        assert den * u == scale * v + offset
    return offset


def panel(p):
    sites = set(range(2 * p))
    states = list(map(frozenset, choose(range(2 * p), p)))
    X = np.array(
        [
            [
                (-1) ** sum(b in s for a, b in d)
                if all((a in s) != (b in s) for a, b in d)
                else 0
                for d in diagrams(p)
            ]
            for s in states
        ],
        dtype=np.int64,
    )
    down = np.array(
        [[set(t) <= s for s in states] for t in choose(range(2 * p), p - 1)],
        dtype=np.int64,
    )
    assert np.all(down @ X == 0)
    scales = [-1, 1, 4 ** (p - 1), 0, 0, -1]
    for j, key in enumerate(states):
        order = sorted(sites - key) + sorted(key)
        result = []
        for s in states:
            a, b, c, d = [1] * (4 - p) + [int(i in s) for i in sorted(key)]
            z = a + b + c + d
            result.append(
                (
                    mask(a, b, c, d),
                    1 + comb(z, 2) + int(z == 4),
                    trajectory(order, s),
                    a * b,
                    a * c * d,
                    -a * b * c * d,
                )
            )
        assert np.array_equal(np.array(result).T @ X, np.outer(scales, X[j]))
    assert np.array_equal(X, (-1) ** p * X[::-1])
    return [s for s in states if 0 in s], X[: len(states) // 2]


def recover(M, chosen):
    """Use floating arithmetic only to propose a candidate. Check both products."""
    A = M[list(chosen)]
    B = np.rint(np.linalg.inv(A)).astype(np.int64)
    assert np.abs(B).max() < 10**6
    assert np.array_equal(B @ A, np.eye(len(A))) and np.array_equal(
        A @ B, np.eye(len(A))
    )
    return M @ B


def prove(M, rows):
    n = len(M[0])
    todo = set(choose(range(len(rows)), 2))
    hits = []
    for basis in choose(range(len(rows)), n):
        saves = todo.intersection(choose(sorted(set(range(len(rows))) - set(basis)), 2))
        if not saves:
            continue
        sq = [rows[i] for i in basis]
        if abs(abs(np.linalg.det(M[sq])) - 1) > 0.25:
            continue
        C = recover(M, sq)
        assert np.array_equal(C @ M[sq], M)
        hits.append((list(basis), sorted(saves), int(np.max(abs(C)))))
        todo -= saves
        if not todo:
            break
    assert not todo
    return {"panel": rows, "bases": hits, "peak": max(e[-1] for e in hits)}


def retained(keys, M):
    edges = [{0, 1}, {1, 7}, {7, 5}, {5, 2}, {2, 0}]
    panel = sorted(
        keys.index(s if 0 in s else set(range(8)) - s)
        for e in edges
        for p in choose([3, 4, 6], 2)
        for s in [e | set(p)]
    )
    A = recover(M, panel[:-1])
    assert np.all(abs(A[panel[-1]]) == 1)
    # Normalize the first fourteen coordinates so the fifteenth equals their sum.
    A = np.column_stack([A * A[panel[-1]], np.zeros(len(A), dtype=np.int64)])
    pairs = list(choose(range(15), 2))
    goal = (1 << len(pairs)) - 1
    cuts = [
        sum(1 << j for j, (a, b) in enumerate(pairs) if (row[a] - row[b]) % 2)
        for row in A
    ]
    assert len(set(cuts)) == len(cuts)
    for a, b, c, d, e in choose(cuts, 5):
        assert a | b | c | d | e != goal
    assert not set(SPARES) & set(panel)
    repair = []
    for a, b in pairs:
        j = next(s for s in SPARES if abs(A[s, a] - A[s, b]) == 1)
        repair.append(j)
    return {"panel": panel, "spares": SPARES, "cuts": cuts, "repair": repair}


def run():
    _, D = panel(3)
    keys, M = panel(4)
    return {
        "six": prove(D, list(range(9))),
        "eight": prove(M, PANEL),
        "pentagon": retained(keys, M),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    args.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")

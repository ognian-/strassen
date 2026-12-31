"""Complete common prices after a one-label deletion at each side."""

import argparse
import json
from itertools import product
from pathlib import Path

from .calibrationsparity import ATOMS, LEGENDS, T, array, atom, dot, operator, saturated
from .calibrationssupport import add

MASKS = [(63, 63), (63, 95), (95, 63), (95, 95)]
# Numbering by lexicographic products of the four signed pairs in LEGENDS.
ODD = {
    1: [-128, 129],
    2: [1, 67, -125, 166],
    4: [1, -11, -91, 241],
    8: [1, 64, -141, -167],
    3: [4, 84, 117, 138],
    5: [1, -11, -91, 241],
    9: [
        (-1, (1, 2), (1, 0), (0, 1), (1, 0)),
        (-1, (0, 1), (1, 0), (1, -1), (2, -1)),
        (1, (0, 1), (0, 1), (1, -1), (1, 0)),
        (1, (1, 1), (1, -1), (1, 0), (1, -1)),
    ],
    7: [1, 16, 96, -134, -161],
    11: [1, -82, -128, 141, -163],
    13: [1, 16, 96, -161, -182],
    14: [-2, 13, 84, 167, 178],
}
# First slope. Each row is a rank-one matrix on factors 1 and 3.
THREE = {
    7: (6, -2, [[1, -2, 3, -6], [0, 0, -10, 10], [5, 0, 5, 0]]),
    11: (2, -1, [[0, 0, -3, 2], [4, -2, 4, -2], [-2, 0, -3, 0]]),
    13: (2, -2, [[-3, 6, -4, 8], [10, -10, 10, -10], [-5, 0, -10, 0]]),
    6: (2, -1, [[3, -2, 3, -2], [-4, 2, -8, 4], [3, 0, 5, 0]]),
}
RESIDUAL = {7: (0, 1, 0, 2), 11: (1, -1, 2, -2), 13: (0, 2, 0, 3), 14: (2, 0, 3, 1)}


def modulo(B):
    def pack(v):
        return sum((dot(v, u) % 2) << j for j, u in enumerate(B))

    goal = pack(T)
    A = {0} | {pack(atom(f)) for f in product(LEGENDS[:3], repeat=4)}
    D = {x ^ y for x, y in product(A, repeat=2)}
    for j, (P, Q) in enumerate(((A, {0}), (A, A), (A, D), (D, D)), 1):
        if any(goal ^ x in Q for x in P):
            return j
    if any(goal ^ x ^ y in D for x, y in product(A, D)):
        return 5
    return 6


def verify_three(terms):
    h, slope, matrices = terms
    readings = [0] * 16
    for s, M in enumerate(matrices, slope):
        u, v, w, x = M
        assert u * x == v * w and any(M)
        for z, (i, j, k, l) in enumerate(product(range(2), repeat=4)):
            readings[z] += M[2 * i + k] * s ** (j + l)
    return [r - h * t for r, t in zip(readings, T, strict=True)]


def obstruction():
    rows = []
    for r, s in product(range(3), repeat=2):
        P = [1, r, r, 1 + r]
        Q = [r, 1 + r, 1 + r, 1 + 2 * r]
        R = [x + y + s * z for x, y, z in zip(P, Q, RESIDUAL[7], strict=True)]

        def det(X):
            a, b, c, d = X
            return (a * d - b * c) % 3

        v = [det([x - y for x, y in zip(P, R, strict=True)])]
        for c in (-1, 1):
            v.append(det([x + c * y for x, y in zip(R, Q, strict=True)]))
        assert any(v)
        rows.append([r, s, v])
    return rows


def run():
    columns = operator()
    reports = []
    for U in range(1, 16):
        W = set()
        for bit, (x, y) in enumerate(MASKS):
            if U >> bit & 1:
                W.update(
                    v
                    for (i, j, k, l), v in columns.items()
                    if x >> i & 1 and x >> j & 1 and y >> k & 1 and y >> l & 1
                )
        B = {}
        for w in sorted(W):
            add(B, w)
        S = saturated(B.values())
        assert len(S) == len(B)
        odd = modulo(S)
        K = next((k for k in ODD if k & U == U and len(ODD[k]) == odd), None)
        if K is not None:
            signs = ODD[K]
            f = array(
                signs
                if K == 9
                else [(1 if c > 0 else -1, *ATOMS[abs(c) - 1]) for c in signs]
            )
            assert all(dot(f, w) == dot(T, w) for w in W)
        else:
            assert U == 15 and odd == 6 and len(B) == 15
        triples = []
        for k, r in THREE.items():
            if k & U == U:
                residual = verify_three(r)
                assert all(dot(residual, w) == 0 for w in W)
                triples.append(k)
        assert triples or U in (14, 15)
        if U in RESIDUAL:
            assert len(B) == 14
            assert all(dot(RESIDUAL[U], [w[j] for j in (5, 7, 13, 15)]) == 0 for w in W)
        reports.append([U, len(B), odd, K, triples])
    return {
        "odd": ODD,
        "three": THREE,
        "residual": RESIDUAL,
        "reports": reports,
        "mod3": obstruction(),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")

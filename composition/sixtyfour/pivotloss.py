"""Disjoint backup cuts with the same integral targets and old scalar receipts."""

from fractions import Fraction as Q
from itertools import combinations, product
from math import lcm

import numpy as np

from ..sixtythree.pivotmultiples import contact, past
from ..sixtytwo.pivotspare import walsh
from ._write import emit


def independent(free, other, H):
    # All pairs and triples with independent columns satisfying three tests.
    m = lcm(*(x.denominator for line in other for j, x in line))
    C = np.array(
        [
            [sum(int(m * x) * H[i, j] for j, x in line) for i in range(16)]
            for line in other
        ]
    )
    out = []
    for J in combinations(free, 3):
        A = C[:, J]
        d = round(np.linalg.det(A))
        if not d:
            continue
        X = np.rint(np.linalg.solve(A, m * d * np.ones(3))).astype(int)
        assert np.array_equal(A @ X, m * d * np.ones(3, dtype=int))
        r = tuple((j, Q(int(x), d)) for j, x in zip(J, X) if x)
        if r not in out:
            out.append(r)
    return out


def rectangles():
    H = walsh(16)
    out = []
    for j, p in enumerate(past(60, "batchdistance")["partial"]):
        P, B = [[[(i, Q(x)), (k, Q(y))] for i, k, x, y in p[z]] for z in ("P", "Q")]
        A, R = [
            independent(
                sorted(set(range(16)) - {i for line in side for i, x in line}), other, H
            )
            for side, other in [(P, B), (B, P)]
        ]
        assert all(contact(u, v) == 1 for u, v in product(P, B + R))
        assert all(contact(u, v) == 1 for u, v in product(A, B))

        def disjoint(items):
            return [
                (i, k)
                for i, k in combinations(range(len(items)), 2)
                if not set(dict(items[i])) & set(dict(items[k]))
            ]

        hits = [sum((contact(r, s) == 1) << k for k, s in enumerate(R)) for r in A]
        free = disjoint(R)
        winners = {}
        for i, k in disjoint(A):
            mask = hits[i] & hits[k]
            if mask.bit_count() < 2:
                continue
            for b, d in free:
                if mask >> b & mask >> d & 1:
                    lines = [A[i], A[k], R[b], R[d]]
                    den = lcm(*(x.denominator for line in lines for h, x in line))
                    key = sum(map(len, lines)), den
                    winners.setdefault(
                        key, [[[h, str(x)] for h, x in line] for line in lines]
                    )
        keep = [
            [c, v, W]
            for (c, v), W in sorted(winners.items())
            if not any((h < c or t != v) and h <= c and v % t == 0 for h, t in winners)
        ]
        out.append([j, len(A), len(R), keep])
    return out


def run():
    data = []
    F = np.array([[0, 1], [1, 0]])
    G = np.array([[1, 1], [0, 1]])
    for n, (s, X, Y) in past(64, "pivotfunds"):
        assert len(X) == len(Y) == 3
        assert all(
            len({k for q in t for k, x in q}) == sum(map(len, t)) for t in (X, Y)
        )
        J = np.array([[int(contact(a, b)) for b in Y] for a in X])
        assert (abs(J) == s).all() and (J == J[0, 0]).all()
        # Row answers in the archive have unit scale. Supply s on this wire.
        for i, j in product(range(3), repeat=2):
            rows = [u for k, u in enumerate(X) if k != i]
            cols = [v for k, v in enumerate(Y) if k != j]
            T = np.zeros((4, 4), dtype=object)
            for x, u in enumerate(rows):
                for y, v in enumerate(cols):
                    T += (
                        s
                        * contact(u, v)
                        * np.kron(
                            np.outer(F[:, x], np.eye(2, dtype=int)[x]),
                            np.outer(G[:, y], np.eye(2, dtype=int)[y]),
                        )
                    )
            assert np.array_equal(T, J[0, 0] * s * np.kron(F, G))
        data.append([n, s, int(J[0, 0]), max(abs(x) for r in Y for k, x in r)])
    return {"mixed": data, "rectangles": rectangles()}


if __name__ == "__main__":
    emit(run)

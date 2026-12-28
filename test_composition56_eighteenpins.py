"""Direct checks of the equality patterns, decoder and cut envelope."""

import json
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path
from unittest import TestCase

import numpy as np
from sympy import GF
from sympy.polys.matrices import DomainMatrix

RECORD = json.loads(
    (Path(__file__).parent / "artifacts/campaign56/eighteenpins.json").read_text()
)


def rank(A):
    return DomainMatrix.from_list(A.tolist(), GF(7)).rank()


def table(shape):
    X = np.array(list(product(*(range(n) for n in shape))))
    # Leave out the last letter instead of the first.
    C = [
        [(v == j).astype(int) for j in range(n - 1)]
        for v, n in zip(X.T, shape, strict=True)
    ]
    U = np.vstack([np.ones(len(X), dtype=int), *[z for col in C for z in col]])
    return (
        X,
        U,
        np.vstack(
            [U, *[r * s for V, W in combinations(C, 2) for r, s in product(V, W)]]
        ),
    )


def carry(X, row):
    q = np.array(
        [
            sum(c[i] for i, c in zip(x, row["coeff"], strict=True)) - row["offset"]
            for x in X
        ]
    )
    assert not (q % 7).any()
    return q // 7


class TestPins(TestCase):
    def test_patterns(self):
        X, U, A = table([2, 2, 2, 3, 3, 3])
        Q = RECORD["classification"]
        self.assertEqual(len(Q["hits"]), 3)
        for row in Q["hits"]:
            J, z = row["words"], np.array(row["weights"])
            f = carry(X[J], row)
            self.assertTrue(z.all())
            self.assertFalse((A[:, J] @ z % 7).any())
            self.assertEqual(f @ z % 7, 1)
            self.assertEqual(rank(A[:, J]), 17)
            self.assertEqual(rank(U[:, J]), 9)
            for x in X[J].T:
                for i in set(x):
                    self.assertEqual(rank(U[:, J][:, x != i]), 8)

    def test_partition(self):
        for row in RECORD["ordinary"]:
            X, _, A = table(row["shape"])
            groups = row["batches"]
            done = []
            if row["shape"][-1] == 4:
                p = RECORD["physical"]
                J = p["last"]
                self.assertEqual(rank(A[:, J]), 32)
                self.assertEqual(rank(np.vstack([A[:, J], carry(X[J], p)])), 33)
                self.assertEqual(rank(A[:, J[:18]]), 17)
                done.extend(J)
            for J in groups:
                self.assertEqual(rank(A[:, J]), len(J))
                done.extend(J)
            self.assertEqual(sorted(done), list(range(len(X))))
            self.assertEqual(
                [len(g) for g in groups[:-1]], [len(A)] * (len(groups) - 1)
            )

    def test_envelope(self):
        # All binary graphs, using a distinct enumeration by active letter counts.
        bound = [0] * 67
        for a in range(5):
            links = [(1 << x) | (1 << y) for x, y in combinations(range(a), 2)]
            graphs = set()
            for flags in product([0, 1], repeat=len(links)):
                absent = [v for v, h in zip(links, flags, strict=True) if h == 0]
                F = tuple(
                    sum(all(w & e != e for e in absent) for w in range(1 << j))
                    for j in range(a + 1)
                )
                graphs.add((sum(flags), F))
            for e, C in graphs:
                for b, d in product(range(4), range(6)):
                    # Compress the large groups against the binary vertices.
                    for x in combinations_with_replacement(range(a + 1), b):
                        for y in combinations_with_replacement(range(a + 1), d):
                            n = C[a] + sum(C[t] for t in x + y)
                            r = 1 + a + b + d + e + sum(x + y)
                            bound[r] = max(bound[r], n)
                            # Add the optional mixed pairs by descending neighbourhood.
                            for k in range(a, -1, -1):
                                count = sum(u >= k for u in x) * sum(
                                    v >= k for v in y
                                ) - sum(u > k for u in x) * sum(v > k for v in y)
                                for _ in range(count):
                                    n += C[k]
                                    r += 1
                                    bound[r] = max(bound[r], n)
        self.assertEqual(bound[1:], RECORD["exception"]["envelope"])
        self.assertGreaterEqual(min(6 * i - bound[i] for i in range(7, 54)), 17)

import unittest
from itertools import combinations

from sympy import Matrix

from composition.fiftyfive.ulamrank import matrix, polynomial, tag_sites
from composition.fiftysix.splitdegree import (
    EXAMPLES,
    bridge_rank,
    certify,
    diagrams,
    observation,
    partial,
)


class TestBridge(unittest.TestCase):
    def test_artificial_cut(self):
        for n in (6, 8):
            for s in range(1, 4):
                for S in combinations(range(n), s):
                    P = tuple(i for i in range(n) if i not in S)
                    self.assertEqual(
                        bridge_rank(n, P), matrix(tag_sites(n // 2, S)).rank()
                    )

    def test_endpoint_lift(self):
        P = EXAMPLES[4]
        j = 2
        k = len(P) - j
        pairs = [
            tuple((a, b) for a, b in u if b < len(P))
            for u in diagrams(k)
            if all(a < len(P) for a, b in u)
        ]
        v = []
        for d in pairs:
            poly = polynomial(P, d)
            rest = set(range(len(P))) - {x for p in d for x in p}
            out = {}
            for s in range((len(P) - 2 * j) // 2 + 1):
                for t in combinations(rest, s):
                    h = sum(P[i] for i in t)
                    for i, b in poly.items():
                        key = (s, h + i)
                        out[key] = out.get(key, 0) + b
            v.append(out)
        allkeys = sorted(set().union(*v))
        expected = Matrix([[x.get(k, 0) for x in v] for k in allkeys])
        M = Matrix(observation(P, j))
        self.assertEqual(expected.T * expected, M.T * M)
        self.assertEqual(M.cols, partial(len(P), j)[1].shape[1])

    def test_twenty(self):
        self.assertEqual(certify(EXAMPLES[-1])[-2:], [[3, 90, 48], [4, 48, 42]])

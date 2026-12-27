"""Independent orbit, lifting, parity and physical-route checks for binary deletion."""

from collections import Counter
from itertools import product
from unittest import TestCase

import numpy as np
from sympy import Matrix

from composition.fiftyfour._editframes import (
    ANCHORS,
    count,
    exact,
    flat,
    groupmat,
    summarize,
    vector,
)
from composition.fiftyfour._editlift import from_projection, isolated, lift
from composition.fiftyfour._paired import canonical, groups, height
from composition.fiftyfour.common import past
from composition.fiftyfour.stars import compare, mix, star
from composition.fiftythree._pairing import gl
from composition.fiftythree.rigidboxes import evaluation


def arrays(L):
    return [tuple(map(np.array, s)) for s in L]


class Projection(TestCase):
    def test_local_count(self):
        # A two-dimensional spare at 00 with inputs from 01 and outputs
        # at 10. A direct scan includes nonzero maps cancelling modulo two.
        M = [vector(i, 4).reshape(2, 2) for i in range(16)]
        maps = [(a, b) for a, b in product(M, repeat=2) if not (b @ a % 2).any()]
        G = [x for x in M if int(Matrix(x).det()) % 2]
        self.assertEqual(len(G), 6)
        os = set()
        for a, b in maps:
            os.add(
                min(
                    (
                        tuple((g @ a % 2).flat),
                        tuple((b @ np.array(Matrix(g).inv(), dtype=int) % 2).flat),
                    )
                    for g in G
                )
            )
        orbs, groups0, split, _ = count([1, 2, 2, 0], [3, 2, 2, 0, 0, 0])
        self.assertEqual(
            (orbs, 6 * groups0, 6 * split), (len(os), len(maps) * gl(9), gl(9))
        )
        self.assertTrue(any((a @ b == 2).any() for b, a in maps))
        self.assertEqual(summarize([1, 0, 0, 0], 1), [8, 1344, 1008, 160272])

    def test_one(self):
        p = past(54, "intact")
        self.assertEqual(p["accepted"], 2184)
        self.assertEqual(p["projections"], 1344)
        self.assertEqual(p["counts"], past(54, "starcounts")["one_deletion"][:4])
        for r in p["orbits"]:
            P = arrays(r["products"])
            D = groupmat(P, 1, True)
            self.assertTrue(set(D) <= set(ANCHORS))
            Q = from_projection(D, [0])
            self.assertEqual(flat(groupmat(P)), flat(groupmat(Q)))
            self.assertTrue(np.array_equal(evaluation(Q), exact(4, [0])))
            with self.assertRaises(ValueError):
                from_projection(D, [3])
        self.assertEqual(sum(r["groups"] * r["connected"] for r in p["orbits"]), 159264)

    def test_multiple(self):
        rng = np.random.default_rng(16)
        for e, c, u in (
            ([0, 0], [1, 2], [6]),
            ([2, 2], [3, 0], []),
            ([2, 1, 3], [3, 3, 1], [9, 9]),
            ([0, 2, 1, 3], [1, 1, 2, 2], [14]),
        ):
            P = mix(star(e, c, u), e, rng)
            Q = from_projection(groupmat(P, len(e), True), e)
            B = compare(P, Q, e)
            self.assertEqual(int(Matrix(B).det()) % 2, 1)
            F = lift(P, e)
            T = exact(len(P[0][1]) // 2, e)
            self.assertTrue(np.array_equal(evaluation(F), T))
            self.assertTrue(
                all(
                    np.array_equal(v % 2, w % 2)
                    for p, q in zip(P, F, strict=True)
                    for v, w in zip(p, q, strict=True)
                )
            )

    def test_singleton(self):
        I = np.eye(10, dtype=int)
        J = I[[0, 1, 2, 3, 5, 6, 7, 8]]
        P = [(s, b @ J, w @ J) for s, b, w in canonical([0, 0])]
        P.append((np.eye(4, dtype=int)[2], I[4], I[9]))
        T = evaluation(P)
        i, j = groups(P)[4][:2]
        P[i][1][:] += P[-1][1]
        P[-1][2][:] -= P[i][2]
        P[-1][1][:] += P[j][1]
        P[j][2][:] -= P[-1][2]
        U = isolated(P, [0, 0], 2)
        self.assertTrue(np.array_equal(evaluation(U), T))

    def test_signing(self):
        R = past(54, "exposure")
        F = arrays(R["first"]["products"])
        P = arrays(past(54, "fourteen")["edited"]["factors"])
        self.assertTrue(np.array_equal(evaluation(P), evaluation(F)))
        self.assertEqual(height(F), 1)
        self.assertEqual(height(P), 2)
        self.assertTrue(
            all(
                np.array_equal(u % 2, v % 2)
                for p, q in zip(P, F, strict=True)
                for u, v in zip(p, q, strict=True)
            )
        )
        for r in R["failures"].values():
            # A contradiction counted directly at all factor entries.
            use = Counter()
            rhs = 0
            P = r["binary"]
            for i, j, k in r["conflict"]:
                terms = [
                    z
                    for z, (s, b, w) in enumerate(P)
                    if s >> i & 1 and b >> j & 1 and w >> k & 1
                ]
                for z in terms:
                    use.update([(z, 0, i), (z, 1, j), (z, 2, k)])
                rhs += len(terms) // 2
            self.assertEqual(rhs % 2, 1)
            self.assertFalse(any(c % 2 for c in use.values()))
        self.assertEqual(sum(d["one"] for s, k, d in R["by_orbit"]), 138816)

    def test_moves(self):
        p = past(54, "blockexposure")
        t = past(54, "ordertrace")
        self.assertEqual(sum(r["one"]["ordered"] for r in p["orbits"]), 130356)
        self.assertEqual(sum(r["two"]["ordered"] for r in p["orbits"]), 160272)
        self.assertEqual(sum(n for k, n in t["depth"]), 103230)
        self.assertEqual(t["fewest_phases"][-1], [3, 7080])
        P = arrays(p["orbits"][-1]["base"])
        labels = ["intact"] + [s for s, g in groups(P).items() if len(g) == 2]
        H = [np.eye(3 if i == 0 else 2, dtype=int) for i in range(len(labels))]
        # Propagate the actual factors by unit column operations, then
        # identify the permitted signed permutation from the stored frame.
        for r in t["example"]["steps"]:
            if r["move"] is not None:
                key, i, j, e = r["move"]
                k = labels.index(key)
                n = len(H[k])
                M = np.eye(n, dtype=int)
                M[j, i] = e
                D = np.array(r["bases"][k]).reshape(n, n)
                Q = np.array(Matrix(H[k] @ M).inv(), dtype=int) @ D
                self.assertTrue(np.array_equal(Q @ Q.T, np.eye(n)))
                H[k] = D
                L = M @ Q
                V = np.array(Matrix(L).inv(), dtype=int).T
                if k == 0:
                    for s, b, w in P:
                        for x, Z in ((b, V), (w, L)):
                            x.reshape(2, -1)[:, 1:] = x.reshape(2, -1)[:, 1:] @ Z
                else:
                    I = groups(P)[key]
                    for pos, Z in ((1, V), (2, L)):
                        C = np.column_stack([P[l][pos] for l in I]) @ Z
                        for l, v in zip(I, C.T, strict=True):
                            P[l][pos][:] = v
            self.assertEqual([x.flatten().tolist() for x in H], r["bases"])
            self.assertEqual(height(P), 1)
            self.assertTrue(np.array_equal(evaluation(P), exact(4, [0])))
        self.assertEqual(
            [[x.tolist() for x in term] for term in P], t["example"]["products"]
        )

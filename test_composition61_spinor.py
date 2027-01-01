"""Independent short checks of the octonionic, geometric and price witnesses."""

import unittest
from collections import Counter
from itertools import combinations, product
from math import comb, gcd

import numpy as np

from composition.fortyseven.common import past


def panel(name):
    return past(61, "spinor" + name)


def signed_table():
    # Build directly from the seven oriented triples instead of doubling.
    table = np.zeros((8, 8, 8), dtype=int)
    table[0] = table[:, 0] = np.eye(8, dtype=int)
    for i in range(1, 8):
        table[i, i, 0] = -1
    for a, b, c in [
        (1, 2, 3),
        (1, 4, 5),
        (6, 1, 7),
        (2, 4, 6),
        (2, 5, 7),
        (3, 4, 7),
        (5, 3, 6),
    ]:
        for i, j, k in ((a, b, c), (b, c, a), (c, a, b)):
            table[i, j, k] = 1
            table[j, i, k] = -1
    return table


def tape(D, key):
    bank = D["banks"][key]
    A = np.zeros((21, bank["count"]), dtype=int)
    for i, v in enumerate(bank["tapes"]):
        for j, q in v:
            A[i, j] = q
    return A


class SpinorGeometryTests(unittest.TestCase):
    def test_split_clock(self):
        D = panel("split")
        self.assertEqual(D["pure"], [4, 4, 2, 2])
        self.assertEqual(D["ordinary"], [4, 2, 2])
        p, q = D["jets_times_sixteen"]
        self.assertEqual(p[0], q[0])
        self.assertNotEqual(p[1], q[1])

        def gaussian(record):
            G = np.array(record)
            return G[..., 0] + 1j * G[..., 1]

        F = gaussian(D["shear"])
        I = np.eye(8)
        T = signed_table()
        u = I[1] + 1j * I[2]
        v = u.conjugate()
        w = gaussian(D["unmarked_complement"]).ravel()
        np.testing.assert_array_equal(F.T @ F, I)
        np.testing.assert_array_equal(F @ I[1], gaussian(D["product"]).ravel())
        np.testing.assert_array_equal(w, v + 2 * I[3] - u)

        def left(x):
            return np.einsum("i,ijk->kj", x, T)

        np.testing.assert_array_equal(F @ left(F.T @ u) @ F.T, left(u))
        np.testing.assert_array_equal(
            F @ left(F.T @ w) @ F.T, left(v) + 2 * left(I[1]) @ left(I[2]) - left(u)
        )

    def test_normal_derivatives(self):
        D = panel("planes")
        T = signed_table()
        self.assertEqual(len(D["pairs"]), 42)
        for a, b, w, J, (re, im) in D["pairs"]:
            self.assertEqual(T[a, b].tolist(), w)
            H = {0, a, b, a ^ b}
            I = [i for i in range(8) if i not in H]
            F = T[a].T @ T[b].T
            self.assertEqual(F[np.ix_(I, I)].tolist(), J)
            self.assertEqual((-2 * T[a][np.ix_(I, I)]).tolist(), re)
            self.assertEqual((2 * T[b][np.ix_(I, I)]).tolist(), im)
            # Directly contract the four complex vectors in E, including
            # their redundant products, against the entire signed table.
            X = (np.eye(8) + 1j * F)[:, I]
            p = np.einsum("ia,jb,ijk->abk", X, X, T)
            u = np.eye(8)[a] + 1j * np.eye(8)[b]
            z = np.array(re) + 1j * np.array(im)
            np.testing.assert_array_equal(p, -z[:, :, None] * u)
        self.assertEqual(D["frames"]["intersections"][1][0], [4, 4])
        self.assertEqual(D["frames"]["intersections"][0][0], [2, 2])
        self.assertEqual(D["spectral"], ["-16"] * 7)
        self.assertIn("z**4", D["transverse"]["contact_two"])
        self.assertEqual(D["transverse"]["det"], "z**2*(z**2 + 4)**4/32")

    def test_exterior_change_of_basis(self):
        D = panel("signs")["exterior"]
        X = np.array(D["columns"])
        U = X[:, :, 0] + 1j * X[:, :, 1]
        np.testing.assert_array_equal(U.conj().T @ U, 2 * np.eye(16))
        T = signed_table()
        Z = np.zeros((8, 8), dtype=int)
        product_matrix = np.eye(16, dtype=int)
        for j, L in enumerate(T):
            G = np.block([[Z, L.T], [L, Z]])
            product_matrix = product_matrix @ G
            e = 1 << (j // 2)
            for i in range(16):
                sign = (-1) ** ((i & (e - 1)).bit_count())
                if j % 2:
                    sign *= -1j if i & e else 1j
                np.testing.assert_array_equal(G @ U[:, i], sign * U[:, i ^ e])
        np.testing.assert_array_equal(product_matrix, np.diag([-1] * 8 + [1] * 8))
        for det, m, tr, s in D["variables"]:
            self.assertEqual(s, -16 * det * m**8)
            self.assertEqual(tr, 160000 * m**8 if det == 9 else 0)

    def test_chern_and_excess(self):
        D = panel("signs")["cycles"]
        self.assertEqual([x[-1] for x in D["ruling"]], [[2, 2, 2], [2, 2, 0]])
        # On either ruling P has intersection 0 or 1. Invert c(E),
        # divide by (1-h), dualize, and use the elementary symmetric
        # functions of the three roots after adding h.
        for p in (0, 1):
            E = [1, 2, 2, 2 * p]
            Q = [E[i] - (E[i - 1] if i else 0) for i in range(4)]
            V = [1]
            for i in range(1, 4):
                V.append(-sum(Q[j] * V[i - j] for j in range(1, i + 1)))
            N = [
                sum(comb(3 - j, i - j) * V[j] * (-1) ** j for j in range(i + 1))
                for i in range(4)
            ]
            self.assertEqual(N, [1, 4, 6, 2 + 2 * p])
            self.assertEqual(N[2] - N[1] + 1, 3)
        for m, num, plane, square, div, half in D["pullback"]:
            self.assertEqual(
                (num, plane, square, div), (m**4, -(m**3), -2 * m**7, gcd(2, m))
            )
            self.assertEqual(half, None if m % 2 else m**3 // 2)

    def test_charts(self):
        D = panel("charts")
        self.assertEqual(
            D["ranks"][:3],
            [
                [2, 1, 1, 1, None, 1],
                [4, 81, 1107, 1107, None, 5937],
                [6, 625, 18733, 38165, [1, 1, 1, 3, 4, 4, 5, 5], 1012348],
            ],
        )
        self.assertEqual(sum(m * n for m, n in D["incidence"]["quartic"]), 105 * 3**4)
        self.assertEqual(len(D["incidence"]["mixed"]), 105)
        for _, _, _, pair, count in D["incidence"]["mixed"]:
            self.assertEqual(pair, 4 * count - 256)
        for d, cuts in D["detectors"]:
            self.assertEqual(sum(n for k, n in cuts), comb(d, d // 2))
            self.assertTrue(all(k > 0 for k, _ in cuts))
        for d, overlap, single in D["overlaps"]:
            m = d // 2
            self.assertEqual(sum(n for k, n in overlap), (m + 1) ** 4)
            self.assertEqual(
                [2 * k - m**3 for k in single],
                [-(m**3) * (-1) ** n.bit_count() for n in range(16)],
            )
        self.assertEqual([x[0][1] for x in D["meridians"]], [63, 31, 15, 7, 7])

    def test_surface_switch(self):
        # A surface switch always compares two Fourier rows for one vertex
        # tuple. Check the phase via the four congruences x_i=eta_a*x_j
        # by direct transport of the actual four coordinates.
        M = [((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 3), (1, 2))]
        for d, rows in panel("charts")["transfers"]:
            self.assertEqual(len(rows), 3 * (d - 1))
            for j, (p, q, r) in enumerate(rows):
                A, B = list(combinations(M, 2))[j // (d - 1)]
                label = [0] * 4
                for (u, v), a in zip(A, p, strict=True):
                    label[u] = a
                    label[v] = -a % d
                self.assertEqual(q, [label[u] for u, v in B])
                x = [0] * 4
                for u, v in B:
                    x[u] = 1
                shifts = [((x[u] - x[v] - 1) // 2) % d for u, v in A]
                # Select scaling of one B-line coordinate by one half-step
                # if needed to ensure both A-ratios have odd exponents.
                if (x[A[0][0]] - x[A[0][1]]) % 2 == 0:
                    for idx in B[1]:
                        x[idx] += 1
                    shifts = [((x[u] - x[v] - 1) // 2) % d for u, v in A]
                self.assertEqual(
                    sum(h * a for h, a in zip(shifts, p, strict=True)) % d, r
                )

    def test_plane_prices(self):
        D = panel("tariff")
        for t, (ids, w) in enumerate(D["fixed"]):
            self.assertEqual(len(ids), [9, 10, 14, 15][t])
            c = Counter()
            for word in range(512):
                c[sum(((256 + j) & word).bit_count() % 2 for j in ids)] += 1
            self.assertEqual(c, dict(w))
            self.assertEqual(min(k for k in c if k), t + 1)
        self.assertEqual(sum(n for _, n in D["decisions"]), 162 * 9)
        for tree, banned in zip(
            [D["tree"], *D["reserves"]], [0, 1, D["tree"][0]], strict=True
        ):
            for fields in product(range(1, 4), repeat=4):
                word = sum(x << (2 * i) for i, x in enumerate(fields))
                node = tree
                used = {banned, 0}
                depth = 0
                while isinstance(node, list):
                    probe = node[0]
                    self.assertNotIn(probe, used)
                    used.add(probe)
                    node = node[1 + ((probe & word).bit_count() % 2)]
                    depth += 1
                self.assertEqual(word, node)
                self.assertLessEqual(depth, 7)


class SpinorBankTests(unittest.TestCase):
    def test_prices_and_receipts(self):
        D = panel("games")
        self.assertEqual(len({(p, s) for _, p, _, s, *_ in D["frames"]}), 168)
        responses = Counter(tuple(z[-1]) for z in D["frames"])
        self.assertEqual(Counter(responses.values()), {2: 84})
        for field in (1, 3):
            self.assertEqual(len({(z[field], tuple(z[-1])) for z in D["frames"]}), 168)
        for key in ["classical", "recursive"]:
            A = tape(D, key)
            recursive = key == "recursive"
            self.assertEqual(len(set(map(tuple, A))), 13 if recursive else 7)
            rows = D["banks"][key]
            self.assertEqual(
                rows["prices"][0][-1],
                [139, 323, 113, 115] if recursive else [141, 99, 141, 99],
            )
            if not recursive:
                for i, (x, y) in enumerate(D["labels"]):
                    for z in range(1, 8):
                        self.assertEqual(
                            A[i, 128 * (z // 4) + 4 * (z % 4)], int((x ^ y) == z)
                        )
            for name, (indices, _, groups) in rows["loss"]:
                worst = {"polar": 12, "u": 4, "frame": 4}[name] if recursive else 14
                self.assertEqual(len(indices), worst)
                for meanings, early in groups:
                    for use in (indices, early):
                        B = A[meanings][:, use]
                        self.assertTrue(
                            np.all(np.count_nonzero(B[:, None] + B, axis=2) >= 2)
                        )

    def test_seven_shift_obstruction(self):
        D = panel("games")
        A = tape(D, "recursive")
        masks = set()
        L = panel("flags")["placements"]["obligations"]
        shifts = [
            [i for i, (a, b) in enumerate(D["labels"]) if a ^ b == u]
            for u in range(1, 8)
        ]
        for col in A.T:
            active = []
            for g in shifts:
                vals = {col[i] for i in g}
                if len(vals) > 1:
                    self.assertEqual(len(vals), 2)
                    mag = 4 if 0 in vals else 1
                    self.assertEqual({abs(v) for v in vals if v}, {mag})
                    active.append(mag)
            if active:
                self.assertLessEqual(len(active), 2)
                self.assertEqual(len(set(active)), 1)
                for g in shifts:
                    vals = {col[i] for i in g}
                    if len(vals) == 1:
                        self.assertEqual(vals, {0})
                masks.add(tuple(k for k, (i, j) in enumerate(L) if col[i] != col[j]))
        self.assertEqual(sorted(map(len, masks)), [2, 2, 2, 4, 4])

    def test_fixed_and_adaptive(self):
        D = panel("games")
        Q = panel("marked")
        A = tape(D, "recursive")
        labels = D["labels"]

        def read(b, j, h):
            x, y = labels[h % 21]
            T = D["frames"][b][0]
            return (-1 if h >= 21 else 1) * A[labels.index(sorted((T[x], T[y]))), j]

        permitted = Q["allowed"]
        self.assertEqual(len(permitted), 21)
        self.assertEqual({D["frames"][b][3] for b in permitted}, {D["frames"][0][3]})
        for group in [
            Q["fixed"],
            {name: x[0] for name, x in panel("flags")["placements"]["orders"].items()},
        ]:
            for terms in group.values():
                self.assertEqual(
                    len({tuple(read(b, j, h) for b, j in terms) for h in range(42)}), 42
                )
        inventory = set()
        for h in range(42):
            node = Q["adaptive"]
            seen = set()
            used = set()
            depth = 0
            while isinstance(node, list):
                b, terms, branches = node
                self.assertIn(b, permitted)
                inventory.add(b)
                seen.add(b)
                y = set()
                for j, q in terms:
                    self.assertNotIn((b, j), used)
                    used.add((b, j))
                    y.add(q * read(b, j, h))
                self.assertEqual(len(y), 1)
                node = dict(branches)[next(iter(y))]
                depth += 1
            self.assertEqual(node, h)
            self.assertLessEqual(depth, 4)
            self.assertLessEqual(len(seen), 2)
        self.assertEqual(inventory, {0, 37, 99})

    def test_signed_phase(self):
        D = panel("phase")
        for c, s, q, v, w, p in D["direct"]:
            self.assertEqual(v * v + w * w, q**4)
            self.assertEqual((v, w), (c * c - s * s, 2 * c * s))
            self.assertEqual(p, [0, 0, 0, 0, 0, q * v, -q * w, 0])
        for key, B in D["banks"].items():
            recursive = key == "recursive"
            self.assertEqual(
                [len(x[2]) for x in B["prices"]],
                [2, 3, 2, 4] if recursive else [2, 4, 3, 6],
            )
            self.assertEqual(len(B["anonymous"]), 12 if recursive else 0)
            for _, _, x, y, ok in B["anonymous"]:
                self.assertFalse(ok)
                self.assertTrue(x <= 0 or y < 0)
            if recursive:
                self.assertEqual(B["active"], B["trace"]["active"])
            else:
                self.assertTrue(all(r[2] is None for r in B["trace"]["prices"]))
            coefficients = dict(B["active"])
            samples = [
                (1, 0, 1),
                (0, 1, 1),
                (-1, 0, 1),
                (0, -1, 1),
                (3, -4, 5),
                (-3, -4, 5),
                (4, 3, 5),
            ]
            for loss in (0, 1):
                if recursive:
                    sel = [98, 107, 138, 139] if loss else [98, 138, 139]
                else:
                    sel = (
                        [128, 149, 170, 191, 140, 153, 143, 154]
                        if loss
                        else [128, 149, 140, 143]
                    )
                seen = {}
                for x, y, q in samples:
                    for d in (-1, 1):
                        for use in combinations(sel, len(sel) - loss):
                            values = []
                            for j in use:
                                a, b, c = coefficients[j]
                                values.append(d * (a * q + b * x + c * y) * 5 // q)
                            p = x, y, d
                            self.assertEqual(
                                seen.setdefault(tuple(sorted(values)), p), p
                            )


if __name__ == "__main__":
    unittest.main()

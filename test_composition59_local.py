import json
import unittest
from fractions import Fraction
from itertools import permutations
from pathlib import Path

from composition.fiftynine.local import allowed


class Local(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(
            (Path(__file__).parent / "artifacts/campaign59/local.json").read_text()
        )

    def test_nodes(self):
        z = self.data["gluing"]
        for p, a, b, _ in z["counts"]:
            self.assertEqual(
                p + 1 - a,
                1
                + sum((x**3 - x - y * y) % p == 0 for x in range(p) for y in range(p)),
            )
            self.assertEqual(
                p + 1 - b,
                1
                + sum((x**3 + 1 - y * y) % p == 0 for x in range(p) for y in range(p)),
            )
        self.assertEqual(z["minors"], [[-109], [-79, -119], [-157, -113]])
        for q, _, L, rows in z["transport"]:
            self.assertEqual(len(rows), 8)
            self.assertEqual((L[0] * L[3] - L[1] * L[2]) % q, q - 1)
            for u, v, w, X, Y in rows:
                self.assertEqual(u, int(X[0] == 0))
                self.assertEqual(v, int(Y[0] == 0))
                for i, j in [(0, 0), (0, 1), (1, 0), (1, 1)]:
                    a = sum(L[2 * i + k] * X[2 * k + j] for k in range(2))
                    b = sum(Y[2 * i + k] * L[2 * k + j] for k in range(2))
                    self.assertEqual((a - (-1 if q == 37 and w else 1) * b) % q, 0)
        rows = self.data["cosets"]
        self.assertEqual(len(rows), 55)
        self.assertEqual(min(Fraction(m, n) for n, g, m, k, t in rows), Fraction(1, 24))

    def test_signs(self):
        for k, r, states in self.data["signed"]:
            for s, row in enumerate(states):
                expect = [True] * 5
                if k >= 2:
                    expect[-1] = (s & 15).bit_count() % 2 == 0
                if k >= 3:
                    expect[:2] = [(s & 28).bit_count() % 2 == 0] * 2
                    expect[2:4] = [(s & 19).bit_count() % 2 == 0] * 2
                self.assertEqual(row, expect)
            self.assertEqual(r, 2 ** (k - 1))

    def test_character(self):
        for p, n, orders, possible, H in self.data["torus"]:
            self.assertEqual(orders, ([p] * (p - 1) + [1]) * 2)
            self.assertEqual(n, p * (p - 1))
            self.assertEqual(possible, list(range(p)))
            self.assertEqual(
                [x for x in H if x[1]], [[p, p + 1, 1], [2 * p, 2 * p + 1, 1]]
            )

    def test_menus(self):
        self.assertEqual(len(allowed()), 14)
        h = self.data["marks"]
        self.assertEqual(h["best"], 5)
        self.assertEqual([len(x[3]) for x in (h["cases"][0], h["cases"][-1])], [8, 4])
        self.assertTrue(any(row[1] == ["ABJ"] and not row[3] for row in h["cases"]))
        self.assertEqual([v for _, _, v in self.data["joint"]["new_marks"]], [23, 24])

    def test_hessian(self):
        a, b = self.data["edited"], 128
        # Derivative from uncentered moments at total 49.
        for u, v, key in [
            ([-3, -2, -1, 0, 1, 2], [-3, -2, -1, 1, 2, 3], "ordinary"),
            ([b**j for j in range(6)], [b ** (6 * j) for j in range(6)], "coded"),
        ]:
            x, y = sum(u), sum(v)
            Z = set()
            for l, r in permutations(range(36), 2):
                i, j = divmod(l, 6)
                k, t = divmod(r, 6)
                Z.add(
                    49 * (x * y + u[i] * v[j] - u[k] * v[t])
                    - (7 * x + u[i] - u[k]) * (7 * y + v[j] - v[t])
                )
            self.assertEqual(len(Z), a[key])
        self.assertEqual(a["coded"], 1260)

    def test_persistent_proofs(self):
        old = Path(__file__).parent / "artifacts/campaign58/geometryproof.json"
        tabs = json.loads(old.read_text())["tables"]["five"]
        for key, table in tabs.items():
            prices = table["transitions"]["changes"]
            base = table["outcomes"][0]["union"]
            self.assertEqual([x[0] for x in prices], [4, 9, 13, 18, 31])
            for retained, goal in [
                ((), 119),
                ((13,), 119),
                ((18,), 120),
                ((13, 18), 128),
            ]:

                def cost(i, j, retained=retained, prices=prices):
                    return sum(
                        n * bool((i | j) & H)
                        - o * (H not in retained and i & j & H == H)
                        for H, o, n in prices
                    )

                if not retained:
                    for z in table["outcomes"]:
                        self.assertEqual(z["union"], base + cost(z["edit"], z["edit"]))
                # Replay by threshold connectivity. At the lower threshold
                # permit every switch, at the optimum only single edits.
                cap = goal - int(key != "packages")
                for step, total, ok in [(5, cap - 1, False), (1, cap, True)]:
                    reach = [0]
                    for i in reach:
                        for j in range(32):
                            if (
                                j not in reach
                                and (i ^ j).bit_count() <= step
                                and cost(i, j) <= total
                            ):
                                reach.append(j)
                    self.assertEqual(31 in reach, ok)

    def test_refined_classes(self):
        from collections import Counter
        from functools import cache

        P = list(permutations(range(6)))

        @cache
        def mul(x, y):
            return tuple(x[j] for j in y)

        one = P[0]

        def closure(gens):
            group = {one}
            turn = [one]
            for a in turn:
                for b in gens:
                    x = mul(a, b)
                    if x not in group:
                        group.add(x)
                        turn.append(x)
            return frozenset(group)

        def label(p):
            f = 1 + sum({i, j} == {p[i], p[j]} for i in range(6) for j in range(i))
            s = mul(p, p)
            if mul(s, s) == one:
                return 2 if f == 4 else f
            return f + 20

        saved = []
        for n, G, m, _, _ in self.data["cosets"]:
            if 16 * m >= n:
                continue
            generators = [P[j] for j in G]
            H = closure(generators)
            self.assertEqual(len(H), n)
            normals = [frozenset({one})]
            for K in normals:
                for x in H - K:
                    aug = closure(
                        K
                        | {
                            mul(mul(g, x), tuple(g.index(i) for i in range(6)))
                            for g in H
                        }
                    )
                    if aug not in normals:
                        normals.append(aug)
            for K in normals[1:]:
                hist = []
                unseen = set(H)
                while unseen:
                    u = next(iter(unseen))
                    coset = {mul(k, u) for k in K}
                    unseen -= coset
                    sizes = Counter(label(s) for s in coset)
                    if len(sizes) > 1:
                        hist.append(sorted(sizes.values()))
                if 16 * sum(len(K) - max(v) for v in hist) < n:
                    self.assertEqual(len(K), 5 if n == 20 else 4)
                    self.assertEqual(
                        hist, [[1, 4]] if n == 20 else [[1, 3]] * (n // 24)
                    )
                    saved.append([n, G])
        self.assertEqual(
            saved,
            [
                [24, [3, 126]],
                [20, [7, 32]],
                [48, [7, 320]],
                [24, [7, 322]],
                [24, [9, 316]],
            ],
        )

    def test_octahedra(self):
        from itertools import product

        records = []
        for q in permutations(range(3)):
            sign = (-1) ** sum(q[i] > q[j] for i in range(3) for j in range(i + 1, 3))
            for s in product((1, -1), repeat=3):
                if s[0] * s[1] * s[2] != sign:
                    continue
                g = tuple(
                    2 * q[i] + (a ^ (s[i] < 0)) for i in range(3) for a in range(2)
                )
                f = 1 + sum({i, j} == {g[i], g[j]} for i in range(6) for j in range(i))
                records.append((q, f, sum(s[i] for i in range(3) if q[i] == i)))
        pairs = [(f, g, u, v) for P, f, u in records for Q, g, v in records if P == Q]
        self.assertEqual(len(pairs), 96)
        self.assertEqual(
            sum(
                f + u == g + v and (f in (1, 8)) == (g in (1, 8))
                for f, g, u, v in pairs
            ),
            90,
        )
        self.assertEqual(sum(u == v for f, g, u, v in pairs), 66)
        # Marking f=4 breaks every compensated transposition coincidence.
        self.assertEqual(
            sum(f + u == g + v and (f == 4) == (g == 4) for f, g, u, v in pairs), 66
        )

    def test_alternative_bit(self):
        from collections import Counter
        from itertools import combinations_with_replacement

        archive = Path(__file__).parent / "artifacts/campaign57_pilot/gln_density.json"
        older = json.loads(archive.read_text())
        nodes = {tuple(p["cycles"]): p["fixed"] for p in older["permutations"]}
        for key, wanted in (("cubic", [1, 4]), ("quartic", [4, 8])):
            defects = []
            for v in older["places"]:
                if key not in v:
                    continue
                a, b = v[key]
                x, y = nodes[tuple(a[2])], nodes[tuple(b[2])]
                self.assertEqual(a[1] - b[1], v["p"] * (y - x))
                if x != y:
                    defects.append(sorted([x, y]))
            self.assertTrue(defects)
            self.assertEqual(defects, [wanted] * len(defects))
        # Integer trace rotations must have orders dividing 12.
        T = {0: 2, 2: 1, 3: 0, 4: -1, 6: -2, 8: -1, 9: 0, 10: 1}
        fibers = Counter()
        for i, x in T.items():
            for j, y in T.items():
                if abs(x - y) != 1:
                    continue
                k = 2 if abs(x * x - y * y) == 3 else 4
                a, b = i * k % 12, j * k % 12
                self.assertEqual(abs(T[a] - T[b]), 3)
                fibers[a, b] += 1
        self.assertEqual(sorted(fibers.values()), [6] * 4)
        counts = ({3: 1, 1: 0, 0: 8, -1: 3}, {3: 1, 1: 6, 0: 8, -1: 9})
        self.assertEqual(
            [
                sum(
                    m * n for x, m in A.items() for y, n in B.items() if abs(x - y) >= 2
                )
                for A, B in combinations_with_replacement(counts, 2)
            ],
            [22, 52, 154],
        )

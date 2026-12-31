"""Independent checks for the rational batching certificates."""

import json
import unittest
from itertools import pairwise, product
from pathlib import Path


def data(k, name):
    return json.loads(
        (Path(__file__).parent / f"artifacts/campaign{k}/{name}.json").read_text()
    )


def sign(x, y):
    return 1 - 2 * ((x & y).bit_count() % 2)


def cluster(graph, x):
    seen = {x}
    todo = [x]
    while todo:
        a = todo.pop()
        for b in graph.get(a, ()):
            if b not in seen:
                seen.add(b)
                todo.append(b)
    return seen


class BridgeWalk(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old = data(59, "pentagon")
        cls.a = data(60, "bridgewalk")
        cls.b = data(60, "bridgewalkpurchase")

    def test_exact_scalar_maps(self):
        for pop, price in (
            (self.a["maps"]["common_deletion"], 1),
            (self.a["maps"]["rank_two"], 10),
            ([self.a["maps"][s] for s in "PQ"], 1800),
        ):
            U, V = [[{int(x): y for x, y in a.items()} for a in M] for M in pop]
            for M in (U, V):
                slots = [x for z in M for x in z]
                self.assertEqual(len(slots), len(set(slots)))
            for p, q in product(U, V):
                self.assertEqual(
                    sum(sign(x, y) * c * d for x, c in p.items() for y, d in q.items()),
                    price,
                )

        def release(T, pairs):
            count = 0
            for i, j in product(range(5), repeat=2):
                count += any(
                    x not in pairs[i] or y not in pairs[j]
                    for x, y in product(T[i], T[j])
                )
            return count

        self.assertEqual(
            release(U, [self.old["direct"][(3 * r - 3) % 5] for r in range(5)]), 16
        )
        self.assertEqual(release(V, self.old["dual"]), 0)

    def test_identified_channels(self):
        # Directly classify the sign cells, then BFS on the singular cells.
        modes = {}
        for i, k in product(range(5), repeat=2):
            s = tuple(
                sign(x, y)
                for x in self.old["direct"][(3 * i - 3) % 5]
                for y in self.old["dual"][k]
            )
            modes[i, k] = [(1, 1, 1, 1), (1, -1, -1, 1), (-1, 1, -1, -1)].index(s)
        self.assertEqual([x[-1] for x in self.a["fifteen"]], [10, 2, 2, 1, 2, 1, 2, 8])
        self.assertEqual(len(self.a["cycles"]), 28)
        for R, C, cycle in self.a["cycles"]:
            self.assertEqual(sum(x.bit_count() for x in R + C), 15)
            graph = {}
            mixed = {}
            for i, j, k, l in product(range(5), repeat=4):
                if (R[i] >> j | C[k] >> l) & 1:
                    continue
                m = modes[i, k], modes[j, l]
                if max(m) < 2:
                    p, q = (0, i, j, m), (1, k, l, m)
                    graph.setdefault(p, set()).add(q)
                    graph.setdefault(q, set()).add(p)
                elif min(m) < 2:
                    mixed[i, j, k, l] = m
            pairs = []
            for i, j, k, l in cycle:
                self.assertIn((i, j, k, l), mixed)
                m = modes[i, k], modes[j, l]
                parts = []
                for b in (1, 0):
                    w = tuple(b if z == 2 else z for z in m)
                    parts.append(
                        (cluster(graph, (0, i, j, w)), cluster(graph, (1, k, l, w)))
                    )
                (d, e), s = parts
                self.assertEqual(d, e)
                pairs.append((d, s))
            (d, (a, b)), (e, (u, v)) = pairs
            self.assertEqual((d, a, b), (e, v, u))

    def test_transfer_path(self):
        lengths = set()
        for a, b in product(range(32), repeat=2):
            i, j = a.bit_count(), b.bit_count()
            if i + j > 8 or i == j == 4 and a != b:
                continue
            graph = {}
            for r, s in product(range(5), repeat=2):
                if a >> r & b >> s & 1 and (r - s) % 5 in (1, 4):
                    graph.setdefault(r, set()).add(s + 5)
                    graph.setdefault(s + 5, set()).add(r)
            lengths.update(len(cluster(graph, x)) for x in graph)
        self.assertEqual(max(lengths), 7)

    def test_bit_on_raw_legs(self):
        # Explicit field multiplication and separate address factors.
        for shift in range(2):
            tables = []
            for j, M in enumerate(self.old["maps"]):
                rows = []
                for old in M[: (5 if shift and j < 2 else 6)]:
                    result = []
                    for x, (a, b) in enumerate(old):
                        if shift and j == 2:
                            a, b = b, a + b
                        if shift and j == 3:
                            a, b = b - a, a
                        for z, (u, v) in enumerate(
                            self.b["coefficients"]["readers"][shift][j]
                        ):
                            if t := u * a + v * b:
                                result.append((2 * x + z, t))
                    rows.append(dict(result))
                tables.append(rows)
            for i, j, k, l in product(*(range(len(t)) for t in tables)):
                A, B, C, D = (t[q] for t, q in zip(tables, (i, j, k, l), strict=True))
                val = sum(
                    A[x] * B[x] * C[y] * D[y] * sign(x, y)
                    for x in A.keys() & B.keys()
                    for y in C.keys() & D.keys()
                )
                self.assertEqual(val, 20 * int(i == j and k == l))

    def test_mixed_minors(self):
        T = self.old["maps"]

        def rows(indices, shift):
            out = []
            for i, k in product(range(5), indices):
                vals = [0] * 8
                for x, y in product(range(16), repeat=2):
                    if T[1][i][x] != [1, 0]:
                        continue
                    a, b = T[2][k][y]
                    c, d = T[3][k][y]
                    if shift == 2 or shift == 1 and k == 5:
                        a, b = b, a + b
                        c, d = d - c, c
                    for j, parts in enumerate(product(T[0][i][x], (a, b), (c, d))):
                        vals[j] += sign(x, y) * parts[0] * parts[1] * parts[2]
                out.append(vals)
            return out

        def rank(v):
            piv = []
            for j in range(8):
                r = next((x for x in v if x[j] % 101), None)
                if r:
                    piv.append(j)
                    v = [
                        [(r[j] * y - x[j] * z) % 101 for y, z in zip(x, r, strict=True)]
                        for x in v
                    ]
            return len(piv)

        base = rows(range(6), 0)
        gauge = rows(range(6), 2)
        self.assertEqual(
            [
                rank(M)
                for M in (
                    base,
                    gauge,
                    base + gauge,
                    rows(range(6), 1),
                    rows([0, 1, 2, 3, 4, 6], 0),
                )
            ],
            [5, 5, 7, 7, 7],
        )
        # Scalar rows have second y leg equal to 1. Multiply with the sixth-axis extension in the other two factors.
        prodrows = []
        for a, b in product(base, rows(range(5), 0)):
            v = [0] * 8
            for i, j in product(range(8), repeat=2):
                for h in range(8):
                    if h & (i ^ j) == (i ^ j) and h & (i | j) == h:
                        v[h] += a[i] * b[j]
            prodrows.append(v)
        self.assertEqual(rank(prodrows), 7)

    def test_two_orders(self):
        for D, item in enumerate(self.b["order"], 2):
            P, Q = item["pair_maps"]
            for M in (P, Q):
                self.assertTrue(all(a * d == b * c for a, b, c, d in M))
                if D == 2:
                    dirs = {
                        tuple((x * (b - c)) % 3 for x in v)
                        for v in M
                        for _, b, c, _ in [v]
                    }
                    self.assertEqual(len(dirs), 4)
                    self.assertNotIn((0, 0, 0, 0), dirs)
            for h, seq in enumerate(item["shifted"], -4):
                self.assertEqual(seq[:2], [D, 2 * h * D])
                self.assertEqual(
                    seq[2:],
                    [4 * x + 2 * y for x, y in pairwise(seq[:4])],
                )
            for label, seq in (("maps", [1, 0, 4, 8, 32]), ("lift", [1, 0, 1, 1, 2])):
                A, B, C, E = item[label]
                price = D if label == "maps" else item["return"][1] // 5
                for i, j, k, l in product(range(2), repeat=4):
                    m = sum(
                        A[x][i] * B[x][j] * C[y][k] * E[y][l] * sign(x, y)
                        for x, y in product(range(4), repeat=2)
                    )
                    self.assertEqual(m, price * seq[i + j + k + l])

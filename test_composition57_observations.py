"""Independent checks for the campaign LVII observations panel."""

import json
import unittest
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path

from composition.fiftyseven import observations_paths as paths
from composition.fiftysix.commonorbit import directed, signvec, transfers
from composition.fiftysix.momentfaces import V

A = json.loads(
    (Path(__file__).parent / "artifacts/campaign57/observations.json").read_text()
)


def wt(z):
    q = list(z)
    while len(q) > 1:
        u, v = q[::2], q[1::2]
        return wt([x + y for x, y in zip(u, v, strict=True)]) + wt(
            [x - y for x, y in zip(u, v, strict=True)]
        )
    return int(bool(q[0]))


class Observations(unittest.TestCase):
    def test_faces(self):
        K = A["faces"][0][4]
        f = Q(14, 13)
        for k in range(260):
            p = Q(k, 78)
            bill = min(
                max(a + p * b + f * c for a, b, c, *_ in policy) for policy, _ in K
            )
            self.assertEqual(
                bill < 5 + f + min(3 * p, p + Q(80, 39)),
                12 < k < 72 or 78 < k < 82 or k > 86,
            )
        self.assertEqual([x[-1] for x in A["faces"][1:]], ["17", "47/3"])

    def test_spectra(self):
        record = A["harmonics"]["common"]
        order = record["address"]
        self.assertEqual(directed(order), [2540, 280])
        families = transfers()
        for name, rows in record["digits"].items():
            self.assertEqual(len(rows), 220)
            for i, j, old, new in rows:
                h = signvec(families[name][i], j, 64)
                values = [0] * 128
                for k, r in enumerate(order):
                    values[r] = h[k % 64] * (1 if k < 64 else -1)
                self.assertEqual([wt(h), wt(values)], [old, new])
                self.assertLess(new, old)
        rows = A["harmonics"]["second"]
        successes = [r[-1][-1][2][0] for r in rows if r[-1][-1][0] < r[3]]
        self.assertEqual(
            [len(rows), successes.count(960), successes.count(968)], [36, 28, 6]
        )
        # Exact slice lower bounds supporting the directed-cost classification.
        b = [0, 0]
        for j in range(1, 7):
            m = len(b) - 1
            b = [
                min(
                    b[r] + b[a - r] + abs(2 * r - a)
                    for r in range(max(a - m, 0), min(m, a) + 1)
                )
                for a in range(2 * m + 1)
            ]
        self.assertEqual([b[i] - i for i in range(1, 5)], [5, 8, 11, 12])
        self.assertTrue(all(b[i] - i > 12 for i in range(5, 23)))
        self.assertTrue(all(b[i] > 17 for i in range(5, 32, 2)))

    def test_paths(self):
        C = A["paths"]["capacity"]
        self.assertEqual([x[2] for x in C], [28, 26, 28, 30, 26, 58, 58, 58, 58])
        for H, _, C, E, _, T in paths.six_design():
            self.assertEqual(C & E, C)
            self.assertFalse(H & E)
            self.assertEqual(len(H | E | T), 64)
        self.assertEqual(
            [max(k for k, _ in rows) for _, rows in A["incidence"]], [6, 7, 11, 15, 27]
        )

    def test_digits(self):
        for k, J, z, counts in A["digits"]["cuts"]:
            for j in J:
                self.assertEqual(
                    sum(
                        a * b
                        for a, b in zip(
                            z, [t for i, t in enumerate(V[j]) if i != k], strict=True
                        )
                    ),
                    0,
                )
            self.assertEqual(not counts[-1][1], k not in (2, 3))
        self.assertEqual([r[-1][0] for r in A["digits"]["trial"][0][2]], [4, 8, 8])

    def test_coalitions(self):
        for _, _, row in A["union"]:
            if not row:
                continue
            _, F, H = row
            for z in range(2048):
                self.assertEqual(all(z & v for v in F), any(z & k == k for k in H))

    def test_lifts(self):
        for edges, C, d, X, M in A["lifts"]["spread"]:
            self.assertEqual(max(max(z[:4]) - min(z[:4]) for z in X), d)
            for (p, q), row in zip(combinations(range(4), 2), M, strict=True):
                V0 = [r[p] + r[q] - r[-1] for r in X]
                self.assertEqual(
                    row, [V0[i] for i in C] + [V0[i] + V0[j] + 1 for i, j in edges]
                )
            self.assertTrue(all(sum(x > 0 for x in row) == 1 for row in [*M, *zip(*M)]))

    def test_receiver(self):
        self.assertEqual(
            [c[-1][2] for c in A["transport"]["curves"] if c[0] == [3, 1, 2, 100]],
            [67, 63],
        )
        for _, _, v, cost in A["transport"]["potential"]:
            self.assertGreaterEqual(min(v[0] - 10, v[1] - 17, cost - 9), 0)
        self.assertEqual(list(map(len, A["rdic"]["forest"]["swap"])), [2, 0, 8])
        for p, m, k, width in A["rdic"]["controller"]["ordered"]:
            self.assertEqual(width, 1 + any(m >> i & 1 for i in p[:k]))

    def test_distinct(self):
        for _, _, _, data in A["exchange"]:
            for kind, bank in enumerate(data):
                for i, ids, d, n, records, costs, lower in bank:
                    self.assertEqual(len({j // 8 for j in ids}), len(ids))
                    self.assertGreaterEqual(d, lower[1])
                    if kind:
                        self.assertEqual(d, 4)
                    self.assertEqual(costs[-1], d * (28 + n.bit_length()))
                    self.assertEqual(
                        any(t == "wrong" for _, t, _, _ in records), i == 3
                    )


if __name__ == "__main__":
    unittest.main()

"""Independent pricing and weighted row tests for the degree-33 example."""

import json
import unittest
from itertools import combinations, combinations_with_replacement, product
from math import comb, prod
from pathlib import Path

import numpy as np

from composition.sixtyone.orbit import V
from composition.sixtyone.scroll_field import K, galois
from composition.sixtyone.traces import dim, terms
from composition.sixtythree.scroll_modes import eliminate

ROOT = Path(__file__).parent / "artifacts"


def data(name):
    return json.loads((ROOT / "campaign63" / (name + ".json")).read_text())


def degree_trial(a, b, n, h):
    result = []
    for s in range(n + 1):
        for t, v in V.items():
            raw = [
                s * x + (n - s) * y + z + u - 32
                for x, y, z, u in zip(a, b, v, h, strict=True)
            ]
            if min(raw) >= 0 and not any(k % 33 for k in raw):
                assert sum(raw) == 33 * (n - 1)
                result.append(
                    [
                        s,
                        t,
                        comb(n, s)
                        * prod(
                            33 * r - i
                            for k, i in zip(raw, v, strict=True)
                            for r in range(1, 1 + k // 33)
                        ),
                    ]
                )
    return result


class Scroll(unittest.TestCase):
    def test_orders(self):
        for k, a, b, rows in data("scroll")["examples"]:
            self.assertEqual(sum(a), k)
            self.assertEqual(sum(b), k)
            for h, pair in rows:
                self.assertEqual(degree_trial(a, b, 1, h), pair)
                self.assertEqual(
                    {tuple(sorted(V[t])) for s, t, m in pair},
                    {tuple(sorted(V[pair[0][1]]))},
                )
            if k < 38:
                h = [8, 0, 5, 18, 6, 21 - 2 * (k - 34)]
                self.assertEqual(degree_trial(a, b, 2, h), [[0, 14, 4], [2, 8, 10]])
            else:
                for n in range(2, 1 + 60 // (k - 33)):
                    for s in range(n + 1):
                        for v in V.values():
                            self.assertGreaterEqual(
                                sum(
                                    (s * x + (n - s) * y + t) // 33
                                    for x, y, t in zip(a, b, v, strict=True)
                                ),
                                n,
                            )

    def test_control_51(self):
        basis = [[*np.roll([16, -8, 4, -2, 1], i), 0] for i in range(5)] + [
            [0, 0, 0, 0, 0, 11]
        ]
        control = np.array(basis) + [8, 8, 8, 8, 8, 0]
        self.assertTrue((control.sum(1) == 51).all())
        for n in range(1, 4):
            for ix in combinations_with_replacement(range(6), n):
                e = control[list(ix)].sum(0)
                for v in V.values():
                    self.assertGreaterEqual(((e + v) // 33).sum(), n)

    def test_last_seven(self):
        items = data("scroll")["two_terms"]["valuation_witnesses"]
        self.assertEqual(len(items), 7)
        for i, j, x, y, n, h, triples, lines, direction in items:
            self.assertEqual(degree_trial(x, y, n, h), triples)
            self.assertEqual(
                [a + b for a, b in zip(x, V[i], strict=True)],
                [a + b for a, b in zip(y, V[j], strict=True)],
            )
            for delta in [0, 1, 1000]:
                v = [a + b * (1 + delta * direction) for a, b in lines]
                self.assertEqual(v.count(min(v)), 1)

    def test_same_scroll(self):
        basis = json.loads((ROOT / "campaign61/scroll_basis.json").read_text())
        m = [[K(*v) for v in row] for row in basis["M"]]
        d = [galois(m[0][j], 16) / m[4][j] for j in range(5)]
        for i, j in product(range(5), repeat=2):
            self.assertEqual(galois(m[i][j], 16), d[j] * m[(i + 4) % 5][j])
        for item in json.loads((ROOT / "campaign61/scroll_surface.json").read_text())[
            "sections"
        ]:
            coeff = {name: K(*v) for name, v in item["coefficients"].items()}
            for name, wt in [
                ("C2", (d[4] / d[1]) ** 2),
                ("theta3", d[0] ** 3),
                ("CD", d[4] * d[3] / (d[1] * d[2])),
                ("c", d[0] * d[1] * d[2]),
                ("r", d[3] * d[2] ** 2),
                ("s", d[4] * d[1] ** 2),
            ]:
                self.assertEqual(galois(coeff[name], 16), wt * coeff[name])

    def test_elimination(self):
        modulus = 331
        for n in [32, 33, 51, 70]:
            rng = np.random.default_rng(n)
            a = rng.integers(0, modulus, (n, n))
            a[np.triu_indices(n, 1)] = 0
            np.fill_diagonal(a, 1)
            rng.shuffle(a)
            b = rng.integers(0, modulus, (7, n))
            x = np.vstack((a, b))
            y = (x @ rng.integers(0, modulus, (n, 7))) % modulus
            r, t = eliminate(np.column_stack((x, y)).astype(float), n)
            self.assertEqual(n, r)
            self.assertFalse(t.any())
            y[-1] += 1
            q, s = eliminate(np.column_stack((x, y)).astype(float), n)
            self.assertEqual(n, q)
            self.assertTrue(s.any())

    def test_quotas(self):
        a, b = [0, 1, 1, 1, 0, 0], [1, 1, 0, 0, 0, 1]
        z = np.zeros((6, 6), int)
        z[:5, :5] = [np.roll([16, -8, 4, -2, 1], i) for i in range(5)]
        z[5, 5] = 11
        v = np.maximum.reduce([a @ z, b @ z, np.zeros(6, int)])
        self.assertEqual(v.tolist(), [17, 15, 9, 12, 0, 11])
        tab = data("scroll_modes")
        self.assertEqual(tab["schedule"][-1][-1], 0)
        self.assertEqual([r[1] for v in tab["ranks"] for r in v], [495] * 4)
        for shift in range(5):
            for d in [a, b, [1, 1, 0, 0, 1, 0], [1, 1, 1, 0, 0, 0]]:
                u = np.r_[np.roll(d[:5], shift), d[5]] @ z
                self.assertEqual(sum(u), 33)
                self.assertTrue(
                    any(
                        all((t * c - x) % 33 == 0 for c, x in zip(V[1], u, strict=True))
                        for t in range(33)
                    )
                )
        table = tab["schedule"]
        self.assertEqual(len(table), 10)
        for k, pair in enumerate(tab["ranks"][0]):
            rows = pair[0]
            for j in range(5):
                shifts = [np.r_[np.roll(d[:5], -j), d[5]] @ z for _, d in rows]
                lo, hi, _ = table[5 * k + j]
                self.assertEqual(lo, np.maximum(0, np.maximum(*shifts)).tolist())
                self.assertEqual(hi, (32 + np.minimum(0, np.minimum(*shifts))).tolist())
        # Direct coverage sample with all six slots, no sentinel and no normalization.
        b = np.random.default_rng(358).integers(0, 33, (1024, 5))
        v = np.column_stack((b, (395 - b.sum(1)) % 33))
        allslots = (v[:, None, :] + np.arange(33)[:, None] * np.asarray(V[1])) % 33
        hits = np.zeros(len(v), dtype=bool)
        for lo, hi, _ in table:
            hits |= (
                (allslots.sum(2) >= 131)
                & (allslots >= lo).all(2)
                & (allslots <= hi).all(2)
            ).any(1)
        self.assertTrue(hits.all())
        exponents = list(terms(12))
        passing = sum(
            all(2 * v[j] + v[j - 1] >= 2 for j in range(5)) for v in exponents
        )
        self.assertEqual(passing - dim(26), 30)

    def test_shared_slots(self):
        windows = data("scroll_thick")
        for r in windows:
            slots = {tuple(x) for x in r["bought"]}
            self.assertEqual(30 * len(slots) - r["distinct"], r["gain"])
            self.assertEqual(r["before"] + r["gain"], r["after"])
            for i, a, c, j in slots:
                for u, v in product(range(a + 1), range(c + 1)):
                    self.assertIn((i, u, v, j), slots)
        self.assertEqual([x["after"] for x in windows], [-23, -27, -88, -215, 14])

    def test_rectangles(self):
        chart = data("product_grid")
        for n, w in chart["examples"].items():
            h, k = w["h"][2], w["k"][2]
            self.assertEqual(
                sum(bool(x and y) for x, y in zip(h, k, strict=True)), int(n == "9")
            )
            vals = set(zip(h, k, strict=True))
            self.assertTrue(
                any(
                    ((a - c) * (d - f) - (e - c) * (b - f)) % 3
                    for (a, b), (c, d), (e, f) in combinations(vals, 3)
                )
            )


if __name__ == "__main__":
    unittest.main()

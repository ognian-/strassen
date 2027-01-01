"""Independent finite tests for hidden laws, whole intersections and early coding."""

import itertools as it
import json
import unittest
from pathlib import Path

from composition.sixtyone.fibres import bill, c, lines, mod, populations, q, single


class Hidden(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.T = populations()
        root = Path(__file__).parent / "artifacts/campaign61"
        cls.out = json.loads((root / "fibres.json").read_text())
        cls.seam = json.loads((root / "fibres_seam.json").read_text())

    def test_examples(self):
        for name, V in self.T.items():
            R = self.out["populations"][name]
            for k, case in R["swaps"].items():
                n, p = map(int, k.split("/"))
                self.assertEqual(
                    case["counts"]["changed"] + case["counts"].get("same", 0),
                    len(V) * (len(V) - 1) // 2,
                )
                for typ, (i, j, l, w) in case["examples"].items():
                    self.assertEqual(len({i, j, l}), 3)
                    a, b, x = (V[t][:n] for t in (i, j, l))
                    self.assertEqual(mod(a, 6 // p) == mod(b, 6 // p), typ == "joint")
                    self.assertTrue(all(any(mod(x, t)) for t in (2, 3)))
                    self.assertTrue(
                        all(
                            (u - v - w * z) % p == 0
                            for u, v, z in zip(a, b, x, strict=True)
                        )
                    )

    def test_middle(self):
        V = self.T["middle"]
        for p in (2, 3):
            self.assertEqual(single(V, p)["counts"]["outside"], 0)
        self.assertEqual(self.seam["middle"]["3"]["counts"], {"2": 180, "3": 10})
        for i, j in it.combinations(range(20), 2):
            if tuple(-x for x in V[i]) != V[j]:
                continue
            t = mod(V[i], 3)
            for x, y in it.combinations(
                [a for k, a in enumerate(V) if k not in (i, j)], 2
            ):
                for v in (1, 2):
                    self.assertNotEqual(
                        t, mod([a + v * b for a, b in zip(x, y, strict=True)], 3)
                    )

    def test_grids(self):
        for name, V in self.T.items():
            info = self.out["populations"][name]["grid"]
            i = info["victim"]
            self.assertNotIn(i, info["grid"])

            def projection(x, which=info["second_minus_third"]):
                return x[0], x[1] - which * x[2]

            self.assertEqual(mod(projection(V[i]), 3), (0, 1))
            self.assertTrue(any(mod(projection(V[i]), 2)))
            self.assertEqual(
                [mod(projection(V[h]), 3) for h in info["grid"]],
                list(it.product(range(3), repeat=2)),
            )
        self.assertEqual(self.seam["seam"]["first"], [[0, 0, 1]] * 2)

    def test_no_affine_decoder(self):
        for p in (2, 3, 5, 7):
            for d in (p, p * p):
                L = lines(d, 2)
                self.assertEqual(any(t.bit_count() == d for t in L), d == 2)
                for a, b in it.combinations(range(d), 2):
                    self.assertTrue(any(mask >> a & mask >> b & 1 for mask in L))
            for u in range(p * p):
                corrections = {}
                for a in range(p * p):
                    key = (u * a) % (p * p)
                    z = u * a**2 % (p * p)
                    self.assertEqual(corrections.setdefault(key, z), z)
        self.assertEqual([q(3, j) for j in range(1, 7)], [2, 3, 6, 9, 18, 27])
        self.assertEqual(self.out["prefix"]["covers"], {"1": 48})

    def test_cubic(self):
        for e, w in enumerate((1, 1, 3, 3, 5, 9, 15, 23)):
            d = 3**e
            pairs = bill(e, 3)
            self.assertEqual((c(e), len(pairs)), (w, w))
            self.assertTrue(
                all(
                    any((x**3 - m * x - b) % d == 0 for m, b in pairs) for x in range(d)
                )
            )

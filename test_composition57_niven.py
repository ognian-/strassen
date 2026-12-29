"""Independent checks for the Niven assessment, separate from the LVII panel registry."""

import json
import unittest
from itertools import combinations
from math import gcd

from composition.lvii_pilot import niven as n
from composition.lvii_pilot import niven_characters as chi
from composition.lvii_pilot import niven_folds as f
from composition.lvii_pilot import niven_path as path
from composition.lvii_pilot import niven_precision as prec
from composition.lvii_pilot import niven_repair as repair


def record(name):
    return json.loads(
        (n.ROOT / "artifacts/campaign57_pilot" / (name + ".json")).read_text()
    )


def reduce_at(m, terms, a):
    h = [0] * m
    for i, x in terms:
        h[i * a % m] += x
    return n.divmod_monic(h, n.cyclo(m))[1]


class Niven(unittest.TestCase):
    def test_inclusion_and_exclusion(self):
        for m in range(1, 37):
            for target in (1, 2, 3, 4, 5, 6, 15, 21, 22, 35):
                if m == target:
                    continue
                P = n.square(target)
                V = reduce_at(m, P, 1)
                self.assertEqual(
                    n.stab(n.primitive(m, P)),
                    tuple(a for a in n.units(m) if reduce_at(m, P, a) == V),
                )
                if target <= 6:
                    prod = (1,) + (0,) * (m - 1)
                    for a in n.units(m):
                        prod = tuple(
                            sum(
                                x * prod[(i - a * j) % m]
                                for j, x in enumerate(n.cyclo(target))
                            )
                            for i in range(m)
                        )
                    t = n.divmod_monic(prod, n.cyclo(m))[1]
                    self.assertFalse(any(t[1:]))
                    self.assertEqual(abs(t[0]), n.total(m, target))

    def test_prices(self):
        self.assertEqual(n.verify_old(), [360, 48, 13])
        a = record("niven")["menus"]
        self.assertEqual([k for k, v in a["from_three"].items() if v == 0], ["(5, 6)"])
        for m in [3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 66, 79, 128]:
            self.assertTrue(n.good(m, 5 if m == 3 or m % 6 == 0 else 6))
            self.assertTrue(n.good(m, n.small(m)))

    def test_primitive_conductors(self):
        for m in (3, 7, 8, 12, 18, 24, 30, 35, 48, 60):
            self.assertEqual(
                sum(chi.degree(k) for f, k, c in chi.layer(m).values()) + 1,
                chi.degree(m) // 2,
            )
            for x in chi.characters(m):
                for i, j in combinations(n.units(m), 2):
                    self.assertEqual((x[i] + x[j] - x[i * j % m]) % (len(x) // 2), 0)
            chi.compare(m, list(range(1, 21)), True)
        a, b = chi.support(30, 3, 7), chi.support(30, 2, 11)
        self.assertEqual(a, b)
        self.assertEqual([z[0] for z in a if any(z[-1])], [15])
        self.assertEqual(record("niven_characters")["totals"][:2], [12795, 567057])

    def test_extra_relations(self):
        partial = record("niven_repair")
        self.assertEqual(partial["partial"][0][0], 24)
        self.assertEqual(partial["extra"], [[30, [[[2, 11], [3, 7]]]]])
        self.assertNotEqual(n.signed(30, 2, 11), n.signed(30, 3, 7))
        self.assertEqual(n.primitive(30, n.square(21)), n.primitive(30, n.square(22)))
        self.assertNotEqual(n.primitive(30, n.square(21)), n.primitive(30, [(0, 1)]))
        for m in (2, 3, 4, 5, 6, 7, 10, 11, 15, 30):
            P, Q = (reduce_at(m, repair.centered(j), 1) for j in (21, 22))
            self.assertEqual(P == Q, m in (6, 30))
            self.assertEqual(P == tuple(-t for t in Q), m == 4)
        self.assertEqual(len(repair.heldout()), 20)

    def test_timing(self):
        T = repair.times()
        self.assertEqual(next(j for j, d, h, b, x, y in T if not b), 2)
        self.assertEqual(
            [(j, x, y) for j, d, h, b, x, y in T if x != y],
            [(10, 7**8, 1), (15, 1, 11**8), (20, 7**8, 1)],
        )
        self.assertEqual(repair.integral()["ordinary"], [31640625, [5] * 4 + [15] * 4])
        self.assertEqual(path.path()["difference"], [1] * 8 + [15] + [0] * 5)

    def test_derivatives_and_parity(self):
        self.assertEqual(path.jets(259), [259, 108, 108, 65664])
        self.assertEqual(path.jets(247), [247, 108, 108, 60480])
        for a, b in [(247, 259), (35, 39)]:
            p = list(n.cyclo(a))
            q = list(n.cyclo(b))
            v = [x - y for x, y in zip(p, q, strict=True)]
            # Compare actual divisibility of the uncentered difference.
            order = 0
            while True:
                v, s = n.divmod_monic(v, n.cyclo(6))
                if any(s):
                    break
                order += 1
                self.assertTrue(any(v))
            self.assertEqual(order, 2 if a == 247 else 1)
        z = record("niven_folds")["triangle"]
        w = f.transfer(z["observations"])
        self.assertEqual(w["offsets"][1][1], [274, 258, 5064, 4968])
        self.assertEqual(w, record("niven_folds")["transfer"])
        for k, states in enumerate(z["observations"]):
            self.assertEqual(sorted(sum(s) % 2 for s in states), [k] * 4)
            for i, j in combinations(range(3), 2):
                self.assertEqual(len({(v[i], v[j]) for v in states}), 4)

    def test_precision(self):
        for target in prec.MARKS:
            x, y = {prec.read(target, j) for j in prec.POINTS}
            self.assertEqual(prec.multiply(x, y), (1, 0, 0, 0))
        data = record("niven_precision")
        for k, h, costs, levels in data["powers"]:
            self.assertEqual(levels[-2:], [[4, 4, 4], [4, 4, 0]])
            self.assertEqual(costs, [sum(h[:2]), sum(h[:2]) + h[3], sum(h[:2]) + h[3]])
        self.assertEqual(data["powers"][0][:3], [1, [2, 3, 4, 4], [5, 9, 9]])
        self.assertEqual(data["powers"][1][:3], [2, [4, 4, 5, 5], [8, 13, 13]])

    def test_folds(self):
        for h in (2, 3, 5, 7):
            for a, b in ((2, 3), (3, 2), (4, 2)):
                self.assertEqual(
                    f.mult(f.rows(h * a, b), f.rows(h, a)), f.rows(h, a * b)
                )
        for h in (3, 4, 6):
            f.fold(h, 5)
        for r in range(2, 27):
            e = n.divmod_monic(n.cyclo(6 * r), n.cyclo(6))[1]
            price = sum(n.cyclo(r))
            self.assertEqual(e[0] ** 2 + e[0] * e[1] + e[1] ** 2, price**2)
            for j in (2, 3, 5, 7, 11, 13):
                if gcd(j, 6) == 1:
                    self.assertEqual(reduce_at(6, n.square(6 * r), j), (price**2, 0))


if __name__ == "__main__":
    unittest.main()

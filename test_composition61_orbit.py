"""Small exact controls for the degree-33 period and support calculations."""

import unittest
from itertools import combinations

import numpy as np

from composition.fiftynine.addressjets import old
from composition.sixtyone import orbit as o
from composition.sixtyone import orbit_lattice as l
from composition.sixtyone import orbit_pairs, orbit_triangles


class OrbitChecks(unittest.TestCase):
    def test_comparison(self):
        c = o.cyclotomic()
        self.assertEqual(c["norm_R_squared"], 3486784401)
        self.assertEqual(c["one_summand_thresholds"], [1, 2, 5, 7])
        self.assertEqual(
            c["relative_factor"]["R"],
            [3, 0, 0, -2, 0, 2, -4, 4, 0, -2, 4, -2, -2, 4, 0, -2, 2, -4, 0, 4],
        )
        self.assertTrue(all(sum(t) % 33 for t in combinations(o.A, 3)))

    def test_cubic_rows_and_weights(self):
        rows = o.baseline()["rows"]
        self.assertEqual(len(rows), 8)
        self.assertEqual(o.classify(3, rows)[0], "parallel")
        self.assertEqual([o.P[t] for t in (2, 17, 5, 14)], [0, 0, 1, 1])
        self.assertEqual(orbit_pairs.second_minor()[1], [1, 2, 2, 3])
        self.assertEqual([len(x["rows"]) for x in o.hard_minors()], [3, 3, 5])

    def test_square_all_labels(self):
        L = tuple(o.turn(b, r) for b in o.SEEDS for r in range(5))
        self.assertFalse(o.rows_for(L))
        tests = o.squares(L)
        self.assertEqual(len(tests), 15)
        self.assertEqual(tests[0][3], (0, 16, 7, 28, 1, 10))

    def test_two_enumerations(self):
        pair = old(61, "orbit_pairs")["pair_reconstruction"]
        case = old(61, "orbit")["degrees"][-1]
        self.assertEqual(
            pair["counts"], [case["collision_rows"], *case["collected_and_rounds"]]
        )
        self.assertEqual(pair["by_size"], case["block_sizes"])
        self.assertEqual(pair["by_size"], [[2, 140], [3, 800]])
        self.assertEqual(
            [h for h, m in pair["late"]], [[list(w) for w in h] for h in o.HARD]
        )
        self.assertEqual(
            case["classes"],
            {"parallel": 730, "cycle": 140, "valuation": 55, "residual": 15},
        )

    def test_forests_and_polarization(self):
        E, W, Q = l.forms()
        self.assertEqual(l.smith(Q), [1] * 18 + [11] * 2)
        self.assertEqual(l.smith(E.T @ E), [1] * 10 + [3] * 8 + [33] * 2)
        self.assertTrue(l.forest(range(20, 33)))
        self.assertFalse(l.forest((0, 3, 11, 14)))
        self.assertEqual(l.ldl(Q)[-1][0], 121)
        self.assertTrue(np.array_equal(W @ (12 * E - W @ E), 3 * E))

    def test_signed_generator_and_census(self):
        data = old(61, "orbit_lattice")
        a, b = [l.period(item["u"]) for item in old(61, "scroll_normal")["families"]]
        seed = a - np.roll(b, 14)
        recipe = data["two_families"]
        self.assertEqual(seed.tolist(), recipe["norm_four_generator"])
        self.assertEqual(l.smith(l.cyclic(seed)), [1] * 20)
        E, W, _Q = l.forms()
        self.assertEqual(
            sum(
                np.roll(seed, i) * m for i, m in enumerate(recipe["first_rectangle"])
            ).tolist(),
            E[:, 0].tolist(),
        )
        reps = data["census"]["orbit_representatives"]
        self.assertEqual(sum(n for e, n, d in reps), 12540)
        self.assertEqual(sum(n for e, n, d in reps if not d), 3960)
        self.assertTrue(
            all(
                np.array(e) @ (12 * np.array(e) - W @ np.array(e)) == 12
                for e, n, d in reps
            )
        )

    def test_two_contexts(self):
        cases = orbit_triangles.run()
        self.assertEqual(cases["controller"]["both"], [42, (0, 1, 3)])
        self.assertEqual(cases["weighted"]["panel"], [6, tuple(range(5))])

    def test_sine_and_reserved_phases(self):
        d = old(61, "orbit_symmetry")
        J = np.array(d["matrix"])
        E, _, Q = l.forms()
        self.assertTrue(np.array_equal(J @ J, np.eye(20, dtype=np.int64)))
        self.assertTrue(np.array_equal(J.T @ Q @ J, Q))
        T11 = np.roll(E, 11, axis=0)[list(l.CORNERS)]
        self.assertTrue(np.array_equal(J @ T11, T11 @ J))
        self.assertEqual(
            sum(r[1] for r in d["price"]["nonunits_replacement_purchases"]), 380
        )
        phases = old(61, "orbit_repairs")["phase"]
        self.assertEqual(len(phases["bad_pairs"]), 22)
        self.assertNotIn([0, 1], phases["bad_pairs"])
        self.assertIn([0, 2], phases["bad_pairs"])

    def test_reciprocal_designs(self):
        d = old(61, "orbit_repairs")
        self.assertEqual(d["common"], [])
        original = d["left"]["through_zero"]
        inverse = d["right"]["through_zero"]
        self.assertEqual(len(original), 30)
        self.assertEqual(
            {tuple(sorted(-t % 11 for t in w)) for w in original},
            set(map(tuple, inverse)),
        )
        left, right, joint = (w["tariffs"] for w in d["schedules"])
        self.assertEqual(left, right)
        self.assertEqual([i for i in range(18) if left[i] != joint[i]], [1, 7, 13])
        self.assertEqual(left[1], 6)
        self.assertEqual(joint[1], 7)

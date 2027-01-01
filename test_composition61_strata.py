"""Small independent controls for LXI signed graphs and integral readback."""

import json
import unittest
from itertools import combinations, product
from math import gcd
from pathlib import Path

import numpy as np

from composition.sixtyone import strata as pl
from composition.sixtyone import strata_join as jo
from composition.sixtyone import strata_kummer as ku
from composition.sixtyone import strata_octic as oc
from composition.sixtyone import strata_stock as st


def panel(s=""):
    return json.loads(
        (
            Path(__file__).parent
            / "artifacts"
            / "campaign61"
            / ("strata" + s + ".json")
        ).read_text()
    )


def expand(entries, n):
    m = np.zeros(n, dtype=np.int64)
    for i, c in entries:
        m[i] = c
    return m


class TestStrata(unittest.TestCase):
    def test_roots_and_subgroups(self):
        for part in (pl.P, pl.Q):
            self.assertEqual(len(pl.orbits(part)), 64)
            self.assertEqual({len(z) for z in pl.orbits(part)}, {8})
        for i, (h, p, q) in enumerate(panel()["subgroups"]):
            self.assertEqual(p[1], [p[0]])
            self.assertEqual(q[0], 344 // len(h))
            self.assertEqual(q[-1][-1] == 1, i in (6, 7))
        self.assertEqual(q[1], [41, 1, 0, 1])

    def test_integral_half_and_degrees(self):
        e = pl.half()
        self.assertEqual(np.count_nonzero(e), 65)
        self.assertEqual(int(8 * e[0] + sum(e[1:])), 64)
        self.assertEqual(e[0], 16)
        self.assertEqual(4 * 8 - 9 * 8 + 64, 3 * 8)
        self.assertEqual(panel()["rational_cycle"]["square_twice"], 288)

    def test_nine_charges(self):
        # Direct residues on a single Q orbit. No bit packed arithmetic.
        bits = panel()["mixed"][0][-1]

        def period(x):
            total = 0
            for b in bits:
                shifts = [0] + [(b // 8**i) % 8 for i in reversed(range(5))]
                v = 1
                for a, (j, k) in zip(x, pl.Q, strict=True):
                    t = (a + shifts[j] - shifts[k]) % 8
                    v *= int(t == 0) - int(t == 7)
                total += v
            return total

        counts = {tuple(ls[0]): sum(map(period, ls)) for ls in pl.orbits(pl.Q)}
        self.assertFalse(any(i % 2 for i in counts.values()))
        self.assertEqual(sum(counts[tuple(i)] for i in panel()["charged"]) % 4, 2)

    def test_polarization(self):
        g = oc.gram()
        self.assertEqual(oc.det(g), 2**276)
        for i, j in product(oc.E, repeat=2):
            for k, t in [(0, 1), (3, 2), (4, 5)]:
                u = 8 * int(i == k) - 2 * int((i - k) % 2 == 0)
                v = 8 * int(j == t) - 2 * int((j - t) % 2 == 0)
                self.assertEqual(g[i * 6 + j, k * 6 + t], 8 * u * v)

    def test_duality_and_deleted_probe(self):
        p = panel("_octic")
        u, v = (np.array(q) for q in p["dual"][:2])
        self.assertTrue(np.array_equal(u @ v, np.eye(6, dtype=np.int64)))
        eye = np.eye(36, dtype=np.int64)
        # Each deleted observation falsely accepts a half of a primitive vector.
        h = -np.kron(v, v)
        self.assertTrue(np.all(np.any(h % 2 != 0, axis=1)))
        self.assertTrue(np.array_equal(h @ (-np.kron(u, u)), eye))
        self.assertEqual(panel("_stock")["half"][:2], [[35], [36]])
        self.assertEqual(p["first_half"], [288, 72])

    def test_actual_rank_eight_control(self):
        data = panel("_glue")["S"]
        v = np.vstack([expand(q, 36) for q in data["terms"]])
        p = oc.periods()[[8 * i + j for i, j in oc.BASIS]]
        self.assertTrue(np.array_equal(v @ p[:, data["unit"]], np.eye(8)))
        self.assertTrue(np.array_equal(v @ oc.gram() @ v.T, 1024 * np.eye(8)))
        self.assertTrue(
            np.array_equal(v[0] @ oc.gram(), 2 * np.array(data["half_pairings"]))
        )

    def test_quarter_lifts(self):
        co = 4 * np.eye(379, dtype=np.int64)
        data = panel("_glue")["saturation"]
        for n, r in data["elimination"]:
            self.assertEqual(379 - n, len(r))
            for s in r:
                t = co[s].sum(axis=0)
                self.assertFalse(np.any(t % 2))
                co[max(s)] = t // 2
        w = co[[372, 378]]
        self.assertTrue(
            np.array_equal(w, np.array([expand(e, 379) for e in data["quarter"]]))
        )
        self.assertEqual(ku.rank(w, 2), 2)
        for i in (0, 1):
            v = np.zeros((6, 6), dtype=np.int64)
            v[[i, i + 4]] = [3, 3, 2, 2, 1, 1]
            self.assertTrue(np.array_equal(v, w[i, 343:].reshape(6, 6)))

    def test_marked_coefficient_recipes(self):
        a, b, c, d = oc.marked()
        z = np.stack([a + c - d, b + c + d])
        for (profile, rows), ix in zip(
            panel("_octic")["recipes"], [[0], [1], [0, 1]], strict=True
        ):
            m = np.vstack([expand(row, 64) for row in rows])
            self.assertTrue(np.array_equal(m @ oc.mat(), z[ix]))
            self.assertEqual(int(np.any(m, axis=0).sum()), 20 if len(ix) == 1 else 32)
            self.assertEqual(int(np.any(m, axis=0).sum()), sum(v[0] for v in profile))

    def test_curved_jet(self):
        motion = panel("_octic")["motion"]
        self.assertEqual(motion["ranks"], [22, 12, 10])
        k = oc.equations(3 * oc.z(0), oc.z(0) - 2 * (oc.z(1) + oc.z(3)))
        u = expand(motion["third_failure"][0], 36)
        self.assertTrue(all(not np.any(q @ u) for q in k.values()))
        self.assertTrue(
            any(np.any(oc.phase(i, j) @ u) for i, j, h in motion["degrees"] if h != 11)
        )
        for d in motion["marked"]:
            v = expand(d, 36)
            self.assertTrue(all(not np.any(q @ v) for q in k.values()))
            self.assertFalse(
                any(
                    np.any(oc.phase(i, j) @ v)
                    for i, j, h in motion["degrees"]
                    if h != 11
                )
            )
            self.assertTrue(np.any(oc.phase(1, 1) @ v))

    def test_signed_phase(self):
        p = panel("_motion")
        d = p["calibration"]
        self.assertEqual(d["period_scaled"], [0, 0, -1024, 0])
        self.assertTrue(
            np.array_equal(
                np.array(d["maps"]).T @ np.array(d["channels_twice"]),
                d["integral_four_times"],
            )
        )
        self.assertEqual([x[-1] for x in p["projector"]["orders"]], [128, 64, 32])
        self.assertEqual(sum(p["projector"]["by_q"].values()), 512)

    def test_stock_certificates(self):
        data = panel("_stock")["stock"]
        a, b, c, d = oc.marked()
        t = np.zeros((8, 8, 2), dtype=np.int64)
        t[:6, :6] = np.stack([a + c - d, b + c + d], axis=1).reshape(6, 6, 2)
        blocks = [t[i::2, j::2].reshape(16, 2) for i, j in product((0, 1), repeat=2)]
        form = [{h: c @ row for h, c in st.cycles().items()} for row in blocks]
        self.assertEqual(len(data["rows"]), 13)
        for uv, ids, total, free in data["rows"]:
            self.assertEqual(total[-1], 64)
            self.assertTrue(all(a <= b for a, b in zip(free, total, strict=True)))
            for block, i in zip(form, ids, strict=True):
                witnesses, _ = data["certificates"][i]
                failed = [
                    h
                    for h, r in block.items()
                    if (any(r) if uv is None else r @ uv != 0)
                ]
                for n, (k, count, mask, bad, lost) in enumerate(witnesses):
                    self.assertGreater(count, 0)
                    self.assertEqual(mask.bit_count(), k)
                    self.assertIn(bad, failed)
                    self.assertEqual(mask & bad, lost)
                    self.assertEqual(lost.bit_count(), n + 1)
                    self.assertGreater(min((mask & h).bit_count() for h in failed), n)

    def test_price_orders(self):
        p = panel("_stock")
        self.assertEqual(
            p["stock"]["rows"][0][2:], [[32, 40, 60, 64], [32, 32, 32, 32]]
        )
        self.assertEqual(p["arithmetic"]["norm_prices"], [[2, 20, 4, 4], [4, 10, 6, 5]])
        self.assertEqual(panel("_octic")["galois"][1:], [6, [2, 2, 0, 2]])

    def test_kummer_height_and_observer(self):
        k = panel("_kummer")["pencils"]
        self.assertEqual(k["affine_dimension"], [3, 4])
        self.assertEqual(k["panel_distances"], [4, 2])
        d = np.array(k["distances3"])
        for v in combinations(range(6), 5):
            i, *ix = v
            w = d[i, ix]
            g = w[:, None] + w[None, :] - d[ix][:, ix]
            self.assertEqual(9 * oc.det(g), 16 * 6**4)
        self.assertEqual(ku.readings(d)[2][0], 6)

    def test_kummer_counts(self):
        k = panel("_kummer")
        self.assertEqual(k["counts"][0][-3:], [96, 56, [14, 6]])
        self.assertEqual(k["counts"][1][-3:], [1176, 1176, [18, 18]])
        self.assertEqual(k["norms"], [["Y", 14, 2, 4, 10], ["K", 10, 4, 6, 4]])
        for _, _, maps in k["graphs"]:
            self.assertEqual(len({tuple(w[2:5]) for w in maps}), 6)
            self.assertEqual(len({w[-1] for w in maps}), 2)

    def test_signed_channels(self):
        k = panel("_join")
        j = np.array(k["branch"]["J"])
        self.assertTrue(np.array_equal(j @ j, -np.eye(2)))
        self.assertTrue(np.array_equal(abs(j) @ abs(j), np.eye(2)))
        for p, _, _, _, _, (_, _, a, b, c, d) in k["branch"]["fields"]:
            self.assertEqual(a, d)
            self.assertEqual(c, [(-b[0]) % p, b[1]])
            self.assertNotEqual(c, b)
        self.assertEqual(len(k["twist"]), 144)
        for m, n, _, _, cost in k["twist"]:
            self.assertEqual(cost, gcd(m, n, 2))

    def test_join_orientation(self):
        k = panel("_join")
        self.assertEqual(k["split"][3], [8, 1764, 252, 72])
        self.assertEqual(len(k["sector"]["characters"]), 24)
        self.assertEqual(len(k["sector"]["milnor"]), 16)
        self.assertEqual(k["lines"]["contraction_twice"], [64, 0])
        for d, _, _, n, hostile in k["simplices"]:
            self.assertEqual(n, (d - 1) ** 2)
            self.assertEqual(hostile, [n, n])
        self.assertEqual(jo.simplex(4)[-1], [9, 9])

    def test_return_group(self):
        from composition.sixtyone.strata_loops import branch_tests

        a = branch_tests()
        self.assertEqual(json.loads(json.dumps(a)), panel("_loops")["action"])
        self.assertEqual(
            [a["index"][t + "_fixed"] for t in ("plane", "quartic", "joint")],
            [32, 64, 256],
        )
        self.assertEqual(a["index"]["joint_set"], 16)
        # Reconstruct the binary abelianization from the two root permutations.
        for c, r, s in a["group"]:
            self.assertEqual((r + s) % 2, c % 2)
            if c % 2 == 0:
                self.assertEqual((r % 2, s % 2), (c // 2 % 2, c // 2 % 2))
        for p, s, x, z, rows in panel("_loops")["fibres"]:
            self.assertEqual((x**8 + 1 + s * x**4 - z**8) % p, 0)
            for e, (r, q, w) in zip((1, -1), rows, strict=True):
                self.assertEqual((r**4 + s - 2 * e) % p, 0)
                self.assertEqual((q**4 + 1 - w * w) % p, 0)

    def test_exact_cycle_inverse(self):
        from fractions import Fraction

        self.assertEqual(
            [x["multiplier"] for x in panel("_octic")["inverse"]], [2, 2, 8, 8, 56]
        )
        affine = [0] * 35 + [Fraction(-1, 37)]
        v = oc.readback(affine, Fraction(-5, 13))
        self.assertEqual(v, {"multiplier": 481, "H": -211, "surfaces": [[0, 0, 13]]})
        with self.assertRaises(ValueError):
            oc.readback([], 0)
        with self.assertRaises(TypeError):
            oc.readback(affine, 0.5)

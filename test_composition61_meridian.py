"""LXI meridian audits. Reconstruct the rows independently of the search loops."""

import json
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import comb
from pathlib import Path
from unittest import TestCase

from composition.sixtyone import (
    meridian,
    meridian_higher,
    meridian_rows,
    meridian_tariff,
)


def panel(suffix=""):
    path = Path(__file__).parent / "artifacts" / "campaign61" / f"meridian{suffix}.json"
    return json.loads(path.read_text())


def possible(e, n, z, columns):
    """Allow every free column at once or remove one explicit column at a time."""
    if n == 0:
        yield ()
        return
    if e[5] >= n * z:
        yield ("tail",) * n
    for b in columns:
        u = tuple(x - y for x, y in zip(e, b))
        if min(u) >= 0:
            for factors in possible(u, n - 1, z, columns):
                yield (b, *factors)


class TestPower(TestCase):
    def test_isolation(self):
        data = panel("_higher")
        active = {int(k): set(map(tuple, u)) for k, u in data["extras"].items()}
        self.assertEqual(list(map(len, active.values())), [15, 95])
        for stage in data["passes"]:
            k, n, z = stage["degree"], stage["order"], stage["floor"]
            self.assertEqual(len(active[k]), stage["before"])
            removed = set()
            for b, t, J, h, F in stage["witness_b_t_J_h_C"]:
                self.assertEqual(sum(h), 60 + n * (33 - k))
                self.assertEqual(sum(J), n - 1)
                self.assertIn(tuple(b), active[k])
                removed.add(tuple(b))
                r = Fraction(1)
                slots = n + 1
                for v, j in zip(meridian_higher.V[t], J):
                    for step in range(j, 0, -1):
                        r *= Fraction(33 * step - v, 33 * slots)
                        slots -= 1
                self.assertEqual(r, Fraction(*F))
                results = []
                for u, v in meridian_higher.V.items():
                    for places in product(range(6), repeat=n - 1):
                        if sorted(places) != list(places):
                            continue
                        q = [places.count(i) for i in range(6)]
                        e = [32 - x - y + 33 * j for x, y, j in zip(v, h, q)]
                        if min(e) < 0:
                            continue
                        for factors in possible(e, n, z, active[k]):
                            results.append((u, q, factors))
                self.assertEqual(results, [(t, J, (tuple(b),) * n)])
            self.assertEqual(len(removed), len(stage["witness_b_t_J_h_C"]))
            active[k] -= removed
        self.assertFalse(active[32])
        self.assertEqual(
            sorted(active[33]), [tuple(b) for b in data["remaining_explicit"]]
        )

    def test_mixed_tail(self):
        data = panel("_higher")
        tail = data["tail"]
        self.assertEqual(
            sum(c for _, c in tail["first_five_cover_multiplicity_at_22"]), comb(26, 4)
        )
        self.assertEqual(tail["half_L1_in_low"][0], [24, 15])
        self.assertEqual(tail["pair_trials"], 12600)
        self.assertEqual(
            sum(c for _, c in tail["mixed_R11_pair_hits_with_multiplicities"]), 25
        )
        for h, _ in tail["mixed_R11_pair_hits_with_multiplicities"]:
            self.assertEqual(h[5], 10)
            for w in meridian_higher.V.values():
                if w[5] == 11:
                    self.assertGreater(max(a + b for a, b in zip(w[:5], h[:5])), 32)

    def test_sharp(self):
        data = panel("_higher")
        for k, levels in data["orders_by_degree_and_leading_R"]:
            self.assertEqual(max(levels), (11 // max(1, 33 - k)) + 1)
            for r, n in enumerate(levels, int(k == 33)):
                self.assertLess((n - 1) * (33 - k + r), 12)
                self.assertGreaterEqual(n * (33 - k + r), 12)
        for k in (32, 33):
            for b in data["extras"][str(k)]:
                self.assertEqual(sum(b), k)
                self.assertTrue(meridian_higher.vanishes(b))
                self.assertLess(b[5], 22)
        self.assertFalse(meridian_higher.vanishes((31, 0, 0, 0, 0, 0)))

    def test_partial(self):
        rows = panel("_rows")
        bands = rows["C3_first_five_small_last"]
        self.assertEqual(
            [r["counts"] for r in bands], [[0, 0], [5, 0], [25, 0], [75, 5]]
        )
        self.assertEqual(meridian_rows.gaps(11), Counter({44: 10}))
        self.assertEqual(
            [len(s[1]) for s in rows["order_characters_half_L1"]], [2, 10, 20]
        )
        for band in bands:
            for columns, pairs, costs in band["pairs_columns_labels_costs"]:
                self.assertEqual(
                    [v for ((_, v), _) in meridian_rows.direct(columns)],
                    [i for i, _ in pairs],
                )
                self.assertGreater(len(costs), 1)
                for i, j in pairs:
                    self.assertEqual(i % 3, j % 3)
                    self.assertEqual(
                        [x + y for x, y in zip(columns[0], meridian_higher.V[i])],
                        [x + y for x, y in zip(columns[1], meridian_higher.V[j])],
                    )

    def test_triple(self):
        rows = panel("_rows")
        mat = rows["triple_rows"]
        self.assertEqual(len(mat), 3)
        self.assertEqual(
            [sum((-1) ** i * (1 + (t == 29)) for i, t in line) for line in mat], [0] * 3
        )
        self.assertEqual([sum((-1) ** i for i, t in line) for line in mat], [0, 1, 0])
        self.assertEqual(
            meridian_rows.turn(meridian_higher.V[1], 1), meridian_higher.V[16]
        )


class TestLoops(TestCase):
    def test_partitions(self):
        data = panel()
        x = data["X33"]
        self.assertEqual(len(x["zero_triples"]), 6)
        for t in range(1, 6):
            for subset in combinations(meridian_higher.V[1], t):
                self.assertNotEqual(sum(subset) % 33, 0)
        self.assertEqual(sum(r[-1] for r in x["blocks_orbit_phase_labels_count"]), 203)
        self.assertEqual(
            sum(
                c
                for b, odd, c in data["sixfold"]["blocks_odd_count"]
                if b > 1 and not odd
            ),
            378,
        )

    def test_actual_frame(self):
        for row in panel()["sixfold"]["branches"]:
            m = row["m"]
            self.assertEqual(row["square"], -2 * m**7)
            for block, (delta, sign, order, pairing) in zip(
                row["blocks"], row["delta_label_class_order_frame_pairing"]
            ):
                labels = (0,) * 4
                self.assertEqual(sign, (-1) ** len(block))
                self.assertEqual(pairing, 1)
                for i in range(1, order + 1):
                    labels = tuple((a + b) % (2 * m) for a, b in zip(labels, delta))
                    self.assertEqual((-1) ** sum(labels), sign**i)
                    self.assertEqual(not any(labels), i == order)

    def test_cubic(self):
        for sizes in ((2, 2, 2), (2, 3, 3), (2, 2, 2, 2), (2, 2, 4)):
            blocks = []
            s = 0
            for n in sizes:
                blocks.append(range(s, s + n))
                s += n
            direct = {
                meridian.blocksum(blocks, r, 3)
                for r in product((-1, 1), repeat=s)
                if sum(r) == 0
            }
            self.assertEqual(direct, meridian.paired(3, sizes))

    def test_deletion(self):
        log = panel("_tariff")
        self.assertEqual(
            [x["tariff"] for x in log["cases"]],
            [1, 1, 2, 3, 3, 4, 5, 6, 6, 7, 8, 9, 10, 10, 11],
        )
        for item in log["cases"]:
            b = item["blocks"]
            tests = item["loop_coefficients"]
            self.assertEqual(len(tests), item["tariff"])
            self.assertEqual(
                item["injective_layers"], [comb(b, r) for r in range(b + 1)]
            )
            for removed, (u, v) in enumerate(item["first_collision_without_loop"]):
                self.assertEqual(len(u), len(v))
                self.assertNotEqual(u, v)
                char = []
                for i in range(b):
                    z = (i in u) - (i in v)
                    char.extend((-z, -z) if z else (-1, 1))
                self.assertEqual(sum(char), 0)
                sums = meridian.blocksum(
                    [range(i, i + 2) for i in range(0, 2 * b, 2)], char, 3
                )
                seen = [
                    i for i, w in enumerate(tests) if meridian_tariff.dot(w, sums) % 3
                ]
                self.assertEqual(seen, [removed])

    def test_projective(self):
        archive = panel("_tariff")
        for h, A in enumerate(archive["projective_sign_matrices"], 2):
            self.assertEqual(len(A), (3**h - 1) // 2)
            for i, row in enumerate(A):
                self.assertEqual(
                    [sum(a * b for a, b in zip(row, w)) for w in A],
                    [3 ** (h - 1) * (j == i) for j in range(len(A))],
                )
        self.assertEqual(archive["lift_hits"], [[1, 63], [2, 162], [3, 9], [4, 9]])

    def test_shortening(self):
        data = panel("_four")
        self.assertEqual(data["trials"], 1493721)
        self.assertEqual(
            sum(r["trials"] for r in data["cases"] if r["opposite_pair"]), 938223
        )
        dirs = data["directions"]
        for n, raw, kept, counts in data["shortened_n_tested_passed_m"]:
            self.assertEqual(kept, len(counts))
            self.assertLess(kept, raw)
            for m in counts:
                self.assertEqual(sum(map(abs, m)), n)
                self.assertLessEqual(m[0], n - 6)
                for r in dirs:
                    score = sum(
                        c * meridian_tariff.sign(meridian_tariff.dot(r, s))
                        for c, s in zip(m, dirs)
                    )
                    self.assertTrue(score and score % 3 == 0)
        for H in (data["fifteen"], data["one_fifth_lift"]["matrix_21"]):
            self.assertEqual(len(H[0]), comb(len(H) + 2, 2))
            for z in product((-1, 0, 1), repeat=len(H)):
                value = sum(
                    meridian_tariff.sign(meridian_tariff.dot(z, s)) for s in zip(*H)
                )
                self.assertEqual(value % 3, 0)
                self.assertEqual(bool(value), any(z))

    def test_signed_charts(self):
        for m in range(1, 6):
            n = 2 * m
            fixed = []
            for subset in combinations(range(n), m):
                signs = [1 if j in subset else -1 for j in range(n)]
                overlap = sum(a * b for a, b in zip(signs, signs[1:] + signs[:1]))
                if abs(overlap) == n:
                    self.assertEqual(overlap, -n)
                    fixed.append(subset)
                if m == 2 and subset == (0, 1):
                    self.assertEqual(overlap, 0)
            self.assertEqual(fixed, [tuple(range(0, n, 2)), tuple(range(1, n, 2))])

    def test_cubic_digit(self):
        G = panel("_four")["one_fifth_lift"]["matrix_21"]
        for x in product(range(3), repeat=5):
            linear = [meridian_tariff.dot(x, c) for c in zip(*G)]
            signed = sum(map(meridian_tariff.sign, linear))
            self.assertEqual(sum(v**3 for v in linear) % 9, signed % 9)
        self.assertEqual([z for z in range(24 // 8) if (23 - 8 * z) % 3 == 0], [1])

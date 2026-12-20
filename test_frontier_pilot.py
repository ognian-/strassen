"""Cross-checks for the XXII assessment, including a direct lift census."""

import json
import unittest
from itertools import combinations, product
from pathlib import Path

from composition import frontier_pilot as p
from composition.ten.digits import route

ARCHIVE = Path(__file__).parent / "artifacts" / "campaign22" / "frontier_pilot.json"


class FrontierPilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads(ARCHIVE.read_text())

    def test_archive(self):
        self.assertEqual(p.render(p.run()), ARCHIVE.read_text())

    def test_edge_minimum_and_update(self):
        # Exhaust *all* three-axis Boolean output functions, not just error panels.
        for table in product((0, 1), repeat=8):
            futures = {tuple(table[m | s] for s in range(8)) for m in range(8)}
            n, _, delta, _ = p.analyse([list(table)])
            self.assertEqual(n, len(futures))
            self.assertEqual(
                delta,
                min(
                    (sum(x != y for x, y in zip(a, b)) for a, b in combinations(futures, 2)),
                    default=None,
                ),
            )
            for a in futures:
                before = p.walsh(a)
                for bit in (1, 2, 4):
                    self.assertEqual(
                        p.walsh([a[i | bit] for i in range(8)]),
                        [0 if i & bit else before[i] - before[i | bit] for i in range(8)],
                    )

    def test_harmonic_counts(self):
        self.assertEqual(self.report["changed"]["faces"], 7944)
        src = self.report["changed"]["records"]
        self.assertEqual(len(src), 640)
        for i, totals in enumerate([(140, 11, 5, 128), (149, 11, 5, 137)], 3):
            rows = [r[i] for r in src if r[i][1]]
            self.assertEqual(
                (
                    len(rows),
                    sum(r[1] > 1 for r in rows),
                    sum(r[4] for r in rows),
                    sum(r[5] for r in rows),
                ),
                totals,
            )
            self.assertEqual(max(r[1] for r in rows), 2)
        for i, total in enumerate([3951, 9618], 1):
            self.assertEqual(sum(r[i][0] for r in self.report["fixed"]), total)
            self.assertEqual(max(r[i][1] for r in self.report["fixed"]), 1)

    def test_lifts_without_elimination(self):
        # IX carry simulation along each route instead of XII floor sums.
        w = self.report["changed"]["witness"]
        columns = []
        for n, x, z, y, _ in w["loops"]:
            columns.append([a - b for a, b in zip(route(n, x, z), route(n, y, z))])
        self.assertEqual(len(columns), 10)
        rows = [r for r in zip(*columns)]
        axes = [[r for r in rows[i : i + 32] if any(r)] for i in range(0, 192, 32)]

        def half(offset, sign):
            for v in product(range(4), repeat=5):
                parity = sum((x & 1) << (offset + i) for i, x in enumerate(v))
                scores = [
                    tuple(sign * sum(x * y for x, y in zip(v, r[offset:])) % 4 for r in block)
                    for block in axes
                ]
                yield parity, scores

        right = list(half(5, -1))
        valid = [0] * 64
        for a, x in half(0, 1):
            for b, y in right:
                mask = sum(1 << j for j in range(6) if x[j] == y[j])
                valid[mask] |= 1 << (a | b)
        for j in range(6):
            for m in range(64):
                valid[m] |= valid[m | 1 << j]
        gaps = []
        for m, current in enumerate(valid):
            separate = valid[0]
            for i in range(6):
                if m >> i & 1:
                    separate &= valid[1 << i]
            gaps.append(separate.bit_count() - current.bit_count())
        table = [
            sum((-1) ** s.bit_count() * g for s, g in enumerate(gaps) if s & m == s)
            for m in range(64)
        ]
        self.assertEqual(w["table"], table)
        self.assertEqual([(i, x) for i, x in enumerate(table) if x], [(25, -1), (30, 1), (31, 1)])
        for m, expected in zip([9, 17], w["spectra"]):
            self.assertEqual(
                expected,
                [
                    sum((-1) ** (s & t).bit_count() * table[m | s] for s in range(64))
                    for t in range(64)
                ],
            )
        self.assertEqual([table[m | 16] for m in (9, 17)], [-1, 0])

    def test_parity_blocks(self):
        self.assertEqual(self.report["block"]["alternating"], [[0, 0], [1, -1]])
        for m, now, later, spectrum in self.report["large"]["samples"]:
            self.assertEqual(now, 1 << 25)
            self.assertEqual(later, now if m & 8 else -now)
            self.assertEqual(spectrum, [[0xFFFF ^ m, 1 << 41]])

    def test_correct_prefix_in_exchange(self):
        # The two wrong guesses shift different bits of the second message.
        # Over F5 count all images of each 4-by-4 error block directly.
        values = self.report["changed"]["witness"]["table"]
        bad = {s for s in range(64) if values[s | 9] != values[s | 17]}
        self.assertEqual(len(bad), 8)
        ranks = {}
        for shifted in (False, True):
            for a, b in product((0, 1), repeat=2):
                images = set()
                for v in product(range(5), repeat=4):
                    first = [x + a * v[i ^ (1 if shifted else 0)] for i, x in enumerate(v)]
                    images.add(
                        tuple(
                            (x + b * first[i ^ (2 if shifted else 0)] - v[i]) % 5
                            for i, x in enumerate(first)
                        )
                    )
                ranks[shifted, a, b] = [5**i for i in range(5)].index(len(images))
            for flip, expected in [(0, 8), (2, 16)]:
                pulled_back = bad | {s ^ flip for s in bad}
                self.assertEqual(len(pulled_back), expected)
                rank = sum(ranks[shifted, s in bad, (s ^ flip) in bad] for s in range(64))
                self.assertEqual(rank, 4 * expected)

    def test_proof_states(self):
        for r, (n, depth, loss) in zip(
            self.report["rdic"], [(16, [1, 3, 8, 12], 1384), (946, [1, 9, 36, 88, 124], 5032)]
        ):
            self.assertEqual((r["states"], r["initial"], r["losses"]), (n, depth, loss))

    def test_shared_clock(self):
        for i, (lo, hi) in enumerate(self.report["clock"]["ratios_micro"]):
            self.assertLess(lo, hi)
            k = 12 if i < 3 else 13
            self.assertLess((k - 1) * 10**6, lo)
            self.assertLess(hi, k * 10**6)
        # Exact two-atom control from multiplying the two cell polynomials.
        f = [1, 23, 4]
        g = [0, 1]
        arms = [p.w.multiply(x, y) for x in (f, g) for y in (f, g)]

        def slack(indices):
            cap = 0
            demand = 0
            for i in indices:
                terms = arms[i]
                demand += sum(terms)
                cap += sum(
                    c * (720 * p.Fraction(1, 8) ** j + 181 * p.Fraction(1, 2) ** j)
                    for j, c in enumerate(terms)
                )
            return 16 * cap - 901 * demand

        self.assertEqual(
            [slack(I) for I in [(0,), (0, 1), (0, 2), (0, 1, 2, 3), (0, 1, 2)]], [17, 7, 7, 0, -3]
        )


if __name__ == "__main__":
    unittest.main()

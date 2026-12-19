"""Independent checks for the proposed missing-label controls."""

import json
from itertools import combinations
from random import Random
from unittest import TestCase

from composition import label_pilot as p
from composition.ten.digits import smith


class LabelTests(TestCase):
    def test_pilot(self):
        saved = json.loads((p.ARCHIVE.parent / "campaign13" / "label_pilot.json").read_text())
        self.assertEqual(json.loads(p.report_json(p.run())), saved)
        self.assertEqual(saved["joint"]["packet"], [1, 80, 125, 10])
        self.assertEqual(saved["joint"]["separately_saturated"], [56, 140, 20, 0])
        self.assertEqual(saved["marked"], [36, 180, 0, 0])
        self.assertEqual(saved["gram"]["squared_norm"], 444528)
        self.assertEqual(saved["bounds"], [36, 2, 1])
        self.assertEqual([r["bits"] for r in saved["histories"]], [6, 5])
        trial = saved["compiler"]
        self.assertEqual(trial["table"]["triples_and_code"]["fibres"], 511)
        self.assertEqual(trial["linear_survivors"], 0)
        self.assertEqual([w["label"] for w in trial["witnesses"]], [0, 1, 2])
        for a, b in combinations(trial["witnesses"], 2):
            self.assertTrue(set(a["hosts"]).isdisjoint(b["hosts"]))
            self.assertEqual(list(map(sum, a["intersections"])), list(map(sum, b["intersections"])))

    def test_small_blocks(self):
        # Compare with ordinary integer Smith reduction, without a prime bound.
        for keys in (p.KEYS[:2], p.KEYS[::13]):
            for saturated in (True, False):
                rows = p.matrix(keys, saturated)
                vals = p.filtration(rows)[0]
                self.assertEqual([7**j for j, n in enumerate(vals) for _ in range(n)], smith(rows))

    def test_decoder_on_original_columns(self):
        # Multiply against the original packet instead of the separately
        # saturated bases used by the decoder.
        for parity in (0, 1):
            keys = [k for k in p.KEYS if sum(k) % 2 == parity]
            _, pivots = p.filtration(p.matrix(keys, True), True)
            vectors = p.decoder(keys, pivots)
            for i, w in enumerate(vectors):
                k, r = divmod(i, 6)
                for j, b in enumerate(keys):
                    sums = [0] * 7
                    for a, t in zip(w, p.levels(b), strict=True):
                        sums[t] += a
                    got = [7 * x - sum(sums) for x in sums[:6]]
                    self.assertEqual(got, [7 * (j == k) * (7 * (h == r) - 1) for h in range(6)])

    def test_three_site_basis(self):
        # Reverse the basis changes by summing the corner, two first
        # differences and a mixed difference for each coefficient.
        for row in p.matrix(p.KEYS):
            corner = row[0]
            for j, entry in enumerate(row):
                k, r = divmod(j, 6)
                dy = row[6 * k] - corner
                dz = row[r] - corner
                mixed = entry - row[6 * k] - row[r] + corner
                self.assertEqual((dy % 7, dz % 7, mixed % 7), (0, 0, 0))
                self.assertEqual(entry, corner + 7 * (dy // 7 + dz // 7 + mixed // 7))

    def test_menus(self):
        rng = Random(150)
        for _ in range(60):
            f = [rng.randrange(1, 64) for _ in range(15)]
            actual = p.hit(f)
            self.assertTrue(all(any(v >> j & 1 for j in actual) for v in f))
            self.assertEqual(
                len(actual), min(m.bit_count() for m in range(64) if all(v & m for v in f))
            )

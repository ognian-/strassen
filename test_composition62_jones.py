import json
import unittest
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path

from composition.sixtytwo.jones import ADVANCED, FIRST, WORDS, installation, mask


def data(name):
    return json.loads(
        (Path(__file__).parent / "artifacts/campaign62" / (name + ".json")).read_text()
    )


def columns(ws, supplements):
    groups, cuts = installation(ws, {w: mask(w) for w in WORDS})
    cols = [1 + 2 * ((groups[0] >> j) & 1) for j in range(72)]
    for i, w in enumerate(supplements):
        for j in range(72):
            cols[j] |= ((cuts[w] >> j) & 1) << (i + 2)
        cols.append(1 << (i + 2))
    return cols


class Jones(unittest.TestCase):
    def test_distance(self):
        panels = data("jones")["binary"]
        self.assertEqual(list(map(len, panels)), [2, 1])
        for ws, stock in zip([FIRST, ADVANCED], panels):
            for panel in stock:
                checks = columns(ws, panel)
                self.assertEqual(len(set(checks)), 80)
                self.assertFalse(
                    set(checks) & {u ^ v for u, v in combinations(checks, 2)}
                )
        prices = data("exchanges")
        self.assertEqual([len(x) for x in prices["nearby"]], [1] * 3)
        self.assertEqual(len(prices["cover"]), 250)
        cols = columns(FIRST, prices["installed"].split())
        for i, words in prices["retirement"].items():
            self.assertIn(int(i), words)
            a, b, c, d = words
            self.assertEqual(cols[a] ^ cols[b], cols[c] ^ cols[d])

    def test_four(self):
        d = data("four")
        base = d["old"].split()
        old = columns(ADVANCED, base)
        counts = Counter(a ^ b for a, b in combinations(old, 2))
        self.assertEqual(sum(comb(n, 2) for n in counts.values()), 2129 * 3)
        self.assertEqual(max(counts.values()), 11)
        for key in ["binary_cover", "integer_cover"]:
            stock = columns(ADVANCED, base + [w for w, _ in d[key]])
            self.assertEqual(
                len({0, *stock, *[a ^ b for a, b in combinations(stock, 2)]}),
                1 + 88 + comb(88, 2),
            )
        m = d["section"]
        self.assertEqual(d["height"], 2 * m + 13824 * m * comb(17, 3) * d["peak"] ** 6)

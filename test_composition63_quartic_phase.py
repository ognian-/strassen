"""Verify the quartic phase ranks and lengths with a smaller coefficient ring."""

import json
import unittest
from collections import Counter
from itertools import product
from pathlib import Path

from composition.sixtytwo.quartic import PAIRS, cone_rank


def responses(charge, phases, shift):
    """Expand the Gaussian model in the integral basis (1, i)."""
    words = {
        w: k
        for k, w in enumerate(
            w for w in product(range(-1, 2), repeat=6) if sum(w) == charge
        )
    }
    rows = []
    for edge in (1, 2, 3, 4, 5, 12, 13, 14, 23):
        i, j = divmod(edge, 10)
        values = phases if edge == 14 else (0, 1, 2) if edge == 1 else (0,)
        for w in words:
            if w[i] != 1 or w[j] != -1:
                continue
            keys = []
            for v in (1, 0, -1):
                u = list(w)
                u[i] = v
                u[j] = -v
                keys.append(2 * words[tuple(u)])
            for t in values:
                for offset in range(2):
                    row = {}
                    for key, exponent in zip(keys, (0, t + 1, 2 * t + 1), strict=True):
                        for s in range(shift + 1):
                            sign, coordinate = divmod((exponent + offset + s) % 4, 2)
                            row[key + coordinate] = (-1) ** sign
                    rows.append(row)
    return 2 * len(words), rows


def binary_smith(width, rows):
    """Use ordinary integer arithmetic modulo 16. One unit pivot at a time."""
    lengths = Counter()
    for level in range(4):
        modulus = 16 >> level
        while True:
            choice = next(
                ((r, k) for r, row in enumerate(rows) for k, x in row.items() if x % 2),
                None,
            )
            if choice is None:
                break
            r, k = choice
            pivot = rows.pop(r)
            inv = pow(pivot.pop(k), -1, modulus)
            lengths[level] += 1
            for row in rows:
                if k not in row:
                    continue
                scale = row.pop(k) * inv
                for j, x in pivot.items():
                    val = (row.get(j, 0) - scale * x) % modulus
                    if val:
                        row[j] = val
                    else:
                        row.pop(j, None)
        rows = [{k: x // 2 for k, x in row.items()} for row in rows if row]
    assert sum(lengths.values()) == width
    return lengths


class GaussianQuartic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = Path(__file__).parent / "artifacts/campaign63"
        cls.record = json.loads((base / "quartic_phase.json").read_text())
        cls.panel = json.loads((base / "quartic.json").read_text())["panel"]

    def test_graph(self):
        graphs = self.record["graph"]
        self.assertEqual(
            [g["gcd"] for g in graphs],
            [[2, 1, 0], [1, 0, 0, 0, 1], [2, 0, 1, 0, 1, 1, 0]],
        )
        expected = [
            {"010", "212"},
            {"101", "202", "040", "303"},
            {"020", "030", "131", "564"},
        ]
        for g, triples in zip(graphs, expected, strict=True):
            self.assertEqual(
                {"".join(str(v) for v, _ in row) for row in g["last"]}, triples
            )
            for a, _, c in g["last"]:
                if a[0] == c[0]:
                    self.assertEqual((a[1] - c[1]) % 2, 0)

    def test_rank(self):
        self.assertEqual(
            self.record["old_deletions"],
            [cone_rank(PAIRS[:j] + PAIRS[j + 1 :]) for j in range(12)],
        )
        self.assertEqual(max(self.record["old_deletions"]), 1105)
        first = [tuple(t) for t in self.panel["fixed"]]
        values = [cone_rank(first)] + [cone_rank([*first, (1, 4, j)]) for j in range(4)]
        self.assertEqual(values, [1088, 1094, 1107, 1107, 1107])

    def test_gaussian(self):
        # Both shifts are needed to distinguish adjacent odd and even valuations.
        for item in self.record["index"]:
            for charge, profile in zip(range(-2, 3), item["sectors"], strict=True):
                for shift in range(2):
                    predicted = Counter()
                    for pi_exponent, count in enumerate(profile):
                        if not count:
                            continue
                        self.assertEqual(pi_exponent % 2, 0)
                        a, r = divmod(pi_exponent // 2 + shift, 2)
                        predicted[a] += count
                        predicted[a + r] += count
                    with self.subTest(
                        phases=item["phases"], charge=charge, shift=shift
                    ):
                        self.assertEqual(
                            binary_smith(*responses(charge, item["phases"], shift)),
                            predicted,
                        )

    def test_whole(self):
        for row, answer in zip(self.record["index"], [664, 728, 664, 566], strict=True):
            profile = row["whole"]
            self.assertEqual(sum(profile), 1107)
            self.assertEqual(sum(j * n for j, n in enumerate(profile)), answer)
            self.assertEqual(row["length"], answer)
            self.assertEqual(profile[0], 972)


if __name__ == "__main__":
    unittest.main()

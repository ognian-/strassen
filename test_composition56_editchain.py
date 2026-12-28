"""Rebuild physical receipts directly in transmission order."""

import json
import unittest
from itertools import combinations
from pathlib import Path

from composition.fiftysix import editchain as ec


def literal(s):
    receipts = {}
    for triple in combinations("012345", 3):
        v = "".join("1" if j in triple else "0" for j in s)
        for i, j in combinations(range(11), 2):
            x = int((v[:i] + v[i + 1 : j] + v[j + 1 :])[::-1], 2)
            receipts.setdefault(x, set()).add(sum(1 << int(k) for k in triple))
    return {x: (min(m) ^ max(m)) & ec.PAIRS[s] for x, m in receipts.items()}


def edits(x):
    w = f"{x:09b}"[::-1]
    yield w
    yield w[:8] + w[7]
    for j in range(9):
        for v in "01":
            yield w[:j] + v + w[j + 1 :]
            yield w[:j] + w[j + 1 :] + v


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(Path("artifacts/campaign56/editchain.json").read_text())

    def test_orders(self):
        for s in ec.PAIRS:
            f, t = ec.instance(s)
            self.assertEqual(f, literal(s))
            for x, Y in t.items():
                self.assertEqual(
                    Y,
                    [
                        v if v in t else -1
                        for u in edits(x)
                        if (v := int(u[::-1], 2)) >= 0
                    ],
                )

    def test_communication(self):
        for s, d in self.data.items():
            f, t = ec.instance(s)
            a, b = d["persistent"]
            self.assertEqual((a ^ b).bit_count(), 1)
            self.assertEqual(f[a] ^ f[b], ec.PAIRS[s])
            self.assertTrue(f[a] and f[b])
            for kind, n in (
                ("cover", 88 if s == ec.JOINT else 108),
                ("partition", 108),
            ):
                cells = [set(xs) for xs in d[kind][2]]
                self.assertEqual(len(cells), n)
                self.assertEqual(set.union(*cells), t.keys())
                if kind == "partition":
                    self.assertEqual(sum(map(len, cells)), len(f))
                for cell in cells:
                    self.assertLessEqual(
                        len({f[x] for x in cell} - {0, ec.PAIRS[s]}), 1
                    )
                    for e in range(38):
                        img = {t[x][e] for x in cell} - {-1}
                        self.assertTrue(any(img <= c for c in cells))
            self.assertEqual(
                [(a, b) for a, b, *_ in d["literal"]],
                [(33, 8), (48, 7)] if s == ec.JOINT else [(50, 9), (80, 7)],
            )

    def test_initial_colouring(self):
        for s, d in self.data.items():
            f, t = ec.instance(s)
            cells = d["two"][1]
            self.assertEqual(set().union(*cells), t.keys())
            self.assertEqual((len(cells) - 1).bit_length(), 5 if s == ec.JOINT else 6)
            # Directly enumerate every pair of commands in a whole colour class.
            for c in cells:
                middle = {
                    tuple(set(v) - {-1}) for v in zip(*(t[x] for x in c), strict=True)
                }
                for B in middle:
                    if not B:
                        continue
                    for Y in zip(*(t[x] for x in B), strict=True):
                        self.assertLessEqual(
                            len({f[y] for y in Y if y >= 0} - {0, ec.PAIRS[s]}), 1
                        )


if __name__ == "__main__":
    unittest.main()

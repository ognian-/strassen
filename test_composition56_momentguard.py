"""Replay the policies on literal prefix digits, retaining a permanent fault."""

import json
import unittest
from pathlib import Path

from composition.fiftysix import momentguard as g


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(Path("artifacts/campaign56/momentguard.json").read_text())

    def test_digits(self):
        for s, record in self.data.items():
            W, _, books = g.family(s)
            displays = list(g.registers(W).values())
            for key, table in record.items():
                target = (
                    books[1]
                    if key in ("plus", "fresh+")
                    else books[2]
                    if key in ("minus", "fresh-")
                    else list(zip(*books[1 if key == "late" else 0 :], strict=True))
                )
                levels = sorted(set(target))
                for fault, (peak, _, checks, _, tree) in table.items():
                    n = worst = 0
                    for w in range(20):
                        digits = [
                            format(z[w] - min(z), f"0{(max(z) - min(z)).bit_length()}b")
                            for z in displays
                        ]

                        def follow(
                            bad=None,
                            tree=tree,
                            fault=fault,
                            digits=digits,
                            levels=levels,
                            target=target,
                            w=w,
                        ):
                            pos = [0] * 25
                            node = tree
                            path = []
                            while len(node) > 1:
                                i, j, L, R = node
                                if j < pos[i]:
                                    self.assertEqual(fault, "transient")
                                for q in range(min(j, pos[i]), j + 1):
                                    v = int(digits[i][q])
                                    v ^= bad == (
                                        (i, q) if fault == "persistent" else len(path)
                                    )
                                    path.append((i, q))
                                node = (L, R)[v]
                                pos[i] = max(pos[i], j + 1)
                            self.assertEqual(levels[node[0]], target[w])
                            return path

                        path = follow()
                        worst = max(worst, len(path))
                        n += 1
                        if fault != "clean":
                            for err in (
                                path if fault == "persistent" else range(len(path))
                            ):
                                worst = max(worst, len(follow(err)))
                                n += 1
                    self.assertEqual((peak, checks), (worst, n))

    def test_reset(self):
        d = self.data[g.ORDER]
        self.assertEqual(d["fresh+"]["clean"][0], 4)
        self.assertEqual(d["fresh+"]["persistent"][0], 9)
        self.assertEqual(d["fresh+"]["transient"][0], 8)
        self.assertEqual(d["plus"]["persistent"][0], 8)
        self.assertIn([4, 708936, 72, 5], d["fresh+"]["persistent"][3])
        self.assertIn([4, 708936, 72, 4], d["fresh+"]["transient"][3])

    def test_one_register(self):
        # A tiny real transcript where the second digit is constant but paid.
        A = [(2, 0, 2, 2)]
        base = (0, 1, (0,), (1,))
        for fault in ("persistent", "transient"):
            d = g.protect(A, [1, 1], "xy", base, fault)
            self.assertEqual(d[0], 3 + (fault == "persistent"))


if __name__ == "__main__":
    unittest.main()

import json
import unittest
from pathlib import Path

from composition.liv_pilot.frames import START, VALUES, G, L, change, record


class LineGame(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ledger = json.loads(Path("artifacts/campaign56/ticking.json").read_text())

    def test_exact_cycle(self):
        p = self.ledger["periodic"]
        self.assertEqual((p["start"], p["period"], p["gain"]), (39, 26, 49))
        for n, b, r, k, h in p["sequence"]:
            self.assertEqual(r, (49 * n) // 26 - int(n == 1) + int(n == 9))
            self.assertLessEqual(b, r)
            self.assertEqual(h, 39 if n == 65 else -1)
            if n in (39, 65):
                self.assertEqual(k, 3232)

    def test_first_disclosure(self):
        for name, mode, hard in (("line", L, [9, 12, 18]), ("square", G, [12, 18])):
            p = self.ledger[name]["prices"]
            self.assertEqual(p["mixed"][0], 9)
            self.assertEqual([x for x, v, _ in p["calls"] if v == 3], hard)
            first = [len(record(2, 0, j)) for j in range(10)]

            def terminal(j, y, mode=mode):
                q = change(mode, START, j)[1]
                return min(len(record(q, y, t)) for t in range(10))

            self.assertEqual(
                min(u + terminal(j, 3) + 2 for j, u in enumerate(first)) - 5, 9
            )
            for x in hard:
                words = [record(2, x, j) for j in range(10)]
                costs = [
                    [len(w) + terminal(j, y) for j, w in enumerate(words)]
                    for y in range(32)
                ]
                g = [[u - min(row) for u in row] for row in costs]
                self.assertEqual(min(max(row[j] for row in g) for j in range(10)), 3)
                for r in range(8):
                    raw = []
                    for j, w in enumerate(words):
                        fixed = ("1" * r + w)[: 8 * ((r + len(w)) // 8)]
                        choices = [
                            k
                            for k, t in enumerate(words)
                            if ("1" * r + t).startswith(fixed)
                        ]
                        raw.append(max(min(row[k] for k in choices) for row in g))
                    self.assertEqual(
                        min(raw), next(z[r][0] for t, v, z in p["calls"] if t == x)
                    )
            self.assertEqual(
                p["worst"],
                [[3] * 4] * 6 + ([[3] * 4] * 2 if mode == L else [[2, 2, 2, 3]] * 2),
            )

    def test_wide_zeros(self):
        for w in VALUES:
            self.assertGreaterEqual(8 + 2 * w.bit_length() - 3, 9)
        for q in range(1, 10):
            self.assertEqual(len(record(q, VALUES[q - 1], q)) + 2, 5)
            self.assertGreaterEqual(1 + min(len(record(q, 0, j)) for j in range(10)), 8)

    def test_comparator_machine(self):
        # Four independently normalized cut rows, with all scalar bills checked
        # against unrestricted shorter parses through the crossing examples.
        from composition.fiftyfour._lagproof import minima, word

        for mode, source in (
            (L, (0, 17, 24, 9, 19, 23, 0, 0, 0, 3)),
            (G, (0, 8, 20, 25, 29, 17, 0, 0, 0, 2)),
        ):
            rows = [{START: 0}]
            offset = [0]
            smallest = 0
            dropped = 0
            for i in range(1, len(source) + 1):
                update = {}
                for width in (1, 2, 4):
                    if width > len(rows):
                        continue
                    for state, price in rows[-width].items():
                        for j in range(10):
                            dest = change(mode, state, j)
                            w = word(state[1], True, source[i - width : i], j)
                            z = offset[-width] + price + len(w)
                            update[dest] = min(update.get(dest, z), z)
                step = min(update.values())
                self.assertIn(step, range(-30, 11))
                smallest += step
                keep = {s: z - step for s, z in update.items() if z <= step + 6}
                dropped += len(update) - len(keep)
                rows = rows[-3:] + [keep]
                offset = [z - step for z in offset[-3:]] + [0]
                self.assertEqual(smallest, minima(mode, source[:i])[0])
            self.assertGreater(dropped, 0)

    def test_restart_and_edits(self):
        for name in ("line", "square"):
            a, b, c = self.ledger[name]["restart"]["combined_then_pieces"]
            self.assertEqual(a - b - c, 6)
            self.assertEqual(self.ledger[name]["interrupted"]["unavoidable"], 1687)
        self.assertEqual(self.ledger["pilot"]["writes"], 1)

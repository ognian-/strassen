"""Variable reserves and the ten-position repair certificate."""

import unittest
from itertools import product

from composition.fortyseven.common import past
from composition.sixty.calibrationsforeign import normalize, projected
from composition.sixty.calibrationsreserve import limits, run_read


class Rollback(unittest.TestCase):
    def test_schedule(self):
        for m in [0, 1, 7, 44, 81, 163, 10**18, 10**41, *range(1, 1000, 7)]:
            b, k, L = limits(m)
            self.assertGreaterEqual(5 * b * b, 6 * m)
            if b > 6:
                self.assertLess(5 * (b - 1) ** 2, 6 * m)
            self.assertGreaterEqual(k * k, b)
            self.assertTrue((L - 1) ** 4 < b**3 <= L**4)

    def test_late_fault(self):
        def replay(word, at, flip):
            p = n = 0
            flags = set()

            def ask(P, mode):
                nonlocal p, n
                n += 1
                vals = []
                for x in P:
                    v = int(word[: len(x)] == x)
                    if p == at:
                        flags.add(mode)
                        v = 1 - v if flip else -1
                    vals.append(v)
                    p += 1
                return tuple(vals)

            w, covered = run_read(len(word), ask)
            self.assertEqual(w, word)
            self.assertLessEqual(p + (4 if covered else 7), 2 * len(w) + 7)
            return p, n, flags

        observed = set()
        for word in ["0" * 81, "01" * 37, "1" * 91, "00" * 81 + "1"]:
            cost, _, _ = replay(word, -1, False)
            for i, flip in product(range(cost), [True, False]):
                _, _, m = replay(word, i, flip)
                observed.update(m)
        self.assertTrue(
            {"partial", "final", "chain", "pair", "full", "bootstrap"} <= observed
        )
        for h, rounded, runs, *_ in past(60, "calibrationsreserve"):
            self.assertEqual(list(limits(h)), rounded)
            self.assertEqual(len(runs), 128 if h == 7 else 5)
            self.assertTrue(all(c <= 2 * h and r <= s for c, r, s, *_ in runs))


class Placement(unittest.TestCase):
    def test_windows(self):
        f = past(60, "calibrationsoverlap")
        self.assertEqual(len(f["records"]), 6435)
        self.assertEqual(f["control"][:2], [[0, 779], [1, 1019]])
        f0 = [row for row in f["records"] if row[1] == -1]
        self.assertEqual(len(f0), 4438)
        self.assertEqual(sum(row[1] != 0 for row in f["records"]), 6237)
        for x, t, a, b, *rest in f0:
            self.assertFalse(a & b)
            self.assertEqual(x, a & ((1 << 25) - (1 << 9)))
            self.assertEqual((a >> 9) & 127, a >> 25)
        for j in range(9, 16):
            self.assertTrue(
                any((r >> j & 1) and (r >> (j + 16) & 1) for r in f["supersets"])
            )

    def test_erasures(self):
        C = past(58, "calibrations_decoder")["overlap"]["columns"]
        edit = projected(C + [C[2][:]])
        self.assertTrue(edit(255))
        self.assertFalse(edit(511))
        self.assertTrue(edit(511 ^ 4))
        f = past(60, "calibrationsforeign")
        self.assertEqual([len(x) for x in f["long"]], [6] * 4)
        self.assertTrue(
            all(
                not row[9] and row[i + 4] and sum(map(bool, row[:8])) == 1
                for i, G in enumerate(f["long"])
                for row in G
            )
        )
        self.assertEqual(sum(f["hist"].values()), 4438)
        self.assertEqual(len(f["viable"]), f["hist"].get("both", 0))
        self.assertEqual(f["count"], 9600)
        self.assertEqual(
            {k: len(u) for k, u in f["trajectories"].items()}, {"7": 92, "8": 168}
        )
        start = sorted(normalize(c[:6]) for c in C[:4])
        for G in f["trajectories"].values():
            for seq in G:
                self.assertEqual(sorted(tuple(x) for x in seq[:4]), start)
                self.assertTrue(all(seq[i] != seq[i - 4] for i in range(4, len(seq))))
                for i in (0, len(seq) - 4):
                    short = [[*v, *([v[5]] * 4)] for v in seq[i : i + 4]]
                    self.assertLessEqual(max(sum(map(bool, c)) for c in short), 9)
            # Directly enumerate dual choices on an actual terminal component.
            C0 = [[*v, *([v[5]] * 4)] for v in G[-1][-4:]] + C[4:]
            self.assertTrue(projected(C0)(255))


class Patches(unittest.TestCase):
    def test_six_lists(self):
        D = past(60, "calibrationsoverlap")["supersets"]
        data = past(60, "calibrationspatch")
        L = [{i for i in range(9, 32) if D[j] >> i & 1} for j in data["core"]]
        self.assertEqual(len(L), 6)
        H = [0] * 6
        for split in range(128):
            if split.bit_count() != 4:
                continue
            A = {i for i in range(9, 16) if split >> (i - 9) & 1}
            B = set(range(9, 16)) - A
            for y in range(16, 25):
                S = [A | {i + 16 for i in A}, B | {i + 16 for i in B} | {y}]
                for j in range(7):

                    def possible(u, j=j):
                        groups = [
                            u & e for i, e in enumerate(L) if i != j and len(u & e) >= 5
                        ]
                        return not groups or (
                            max(map(len, groups)) == 5
                            and len(set.intersection(*groups)) >= 4
                        )

                    if all(possible(u) for u in S):
                        self.assertLess(j, 6)
                        H[j] += 1
        self.assertEqual(H, [16, 3, 4, 7, 32, 20])
        self.assertEqual(H, [r[1] for r in data["one_less"]])


class Credit(unittest.TestCase):
    def test_two_level_truth(self):
        G = past(60, "calibrationscredit")
        self.assertEqual(
            [max(v[2] for v in rows) for _, _, rows, _ in G], [8, 39, 61, 102]
        )
        self.assertEqual(sum(x[-1] for _, _, _, S in G for x in S), 9264)
        for h, (b, k, L), _, _ in G:
            self.assertGreaterEqual(2 * b * b, 3 * h)
            if b > 6:
                self.assertLess(2 * (b - 1) ** 2, 3 * h)
        for n in (33, 301):
            asked = []

            def oracle(paths, mode, asked=asked):
                asked.append((mode, len(paths)))
                return tuple(
                    -1 if mode == "partial" and i == 0 else 0 for i in range(len(paths))
                )

            word, spent = run_read(n, oracle, True)
            self.assertEqual(word, "0" * n)
            self.assertTrue(spent)
            self.assertLessEqual(sum(z[1] for z in asked) + 4, 2 * n + 7)
            self.assertIn(("truth", 3), asked)

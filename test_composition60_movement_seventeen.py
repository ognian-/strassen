"""Literal last replies after the transfer to three changes."""

from itertools import product
from unittest import TestCase

import numpy as np

from composition.fiftyseven.movement import read
from composition.sixty.movement_phase import DIRS, area, quartet
from composition.sixty.movement_seventeen import MENU, TAILS, W


class Last(TestCase):
    def test_population(self):
        D = read("movement_seventeen_pool", 60)
        self.assertEqual([tuple(q) for q, _, _ in D["attempts"]], list(MENU))
        self.assertEqual(
            [n for _, _, n in D["attempts"]],
            [138160, 19206, 5758, 1440, 1194, 1036, 38, 36],
        )
        self.assertEqual(sum(v for k, _, v in D["tallies"] if k == "histories"), 441000)
        self.assertEqual(min(k for _, k, _ in D["overlap"]), 6)
        self.assertEqual(sum(n for _, _, n in D["overlap"]), 29)
        self.assertEqual(len(D["unresolved"]), 36)
        self.assertEqual(len({tuple(w) for w in D["unresolved"]}), 36)

    def test_adaptive(self):
        M = quartet()
        D = read("movement_seventeen_last", 60)
        self.assertEqual(D["triples"], 2744)
        residual = read("movement_seventeen_pool", 60)["unresolved"]
        flips = set(map(tuple, D["change_on"]))
        self.assertEqual(len(flips), D["risks"][0])
        schedule = []
        replies = []
        for h, x, y in product(range(36), range(1, 13), range(1, 13)):
            pair = TAILS[int((h, x) in flips)]
            schedule.append((*W, 2, *pair))
            replies.append((*residual[h], x, y))
        # All first and second nonzero replies. Retain every possible
        # gain and mark all attainable answers at the final probe.
        order = np.asarray(schedule)
        obs = np.asarray(replies)
        G = np.arange(1, 13, dtype=np.int16)
        n = len(obs)
        target = np.zeros((n, 12), dtype=np.int8)
        for m in M:
            Q = np.asarray([area(m, p, 13) for p in DIRS], dtype=np.int16)
            B = np.zeros((4, n, 12), dtype=np.int8)
            for k in range(16):
                B[1:] = np.minimum(B[1:], B[:3].min(axis=2, keepdims=True))
                B += (obs[:, k, None] != (G * Q[order[:, k], None]) % 13)[None, :, :]
            V = (
                (B[3] <= 4)
                | (B[3].min(axis=1, keepdims=True) < 4)
                | (B[2].min(axis=1, keepdims=True) <= 4)
            )
            target[np.arange(n)[:, None], (G * Q[order[:, 16], None]) % 13 - 1] += V
        self.assertEqual(target.max(), 1)

    def test_necessary_feedback(self):
        d = read("movement_latest", 60)
        self.assertEqual(len(d["openings"]), 8)
        self.assertEqual(sum(d["visits"]), 82183)
        M = quartet()
        for row in d["openings"]:
            i, j = row["pair"]
            alphabet = {
                area(M[i], p, 13) * pow(area(M[j], p, 13), -1, 13) % 13 for p in DIRS
            }
            X = set(row["ratios"])
            self.assertEqual((len(alphabet), len(X)), (7, 5))
            self.assertLess(X, alphabet)
            for x, y, z in product(alphabet, repeat=3):
                if X & {x, y, z}:
                    continue
                self.assertLessEqual(len({x, y, z}), 2)
            for label, stored in zip((i, j), row["credits"], strict=True):
                # Exact change count, including every trajectory segment.
                states = {(g, 0): 0 for g in range(1, 13)}
                for q, v in zip(row["word"], row["replies"], strict=True):
                    work = {}
                    r = area(M[label], DIRS[q], 13)
                    for (g, t), errors in states.items():
                        for h in range(1, 13):
                            key = (h, t + (g != h))
                            if key[1] <= 3:
                                work[key] = min(
                                    work.get(key, 99), errors + (h * r % 13 != v)
                                )
                    states = work
                for s in range(4):
                    self.assertEqual(
                        stored[s],
                        [min(states[g, t] for t in range(s + 1)) for g in range(1, 13)],
                    )
            A, B = row["credits"]
            for x in X:
                for reserve in range(3):
                    self.assertTrue(
                        any(
                            a <= 4
                            and c <= 4
                            and a + c <= 6 + reserve
                            and s + t <= 6 - reserve
                            for s, u in enumerate(A)
                            for t, z in enumerate(B)
                            for g, a in enumerate(u, 1)
                            for h, c in enumerate(z, 1)
                            if h == x * g % 13
                        )
                    )

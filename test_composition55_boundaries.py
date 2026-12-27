"""Recheck both boundary examples using independent state descriptions."""

import unittest
from itertools import pairwise

from composition.fiftyfive import boundaries as sup
from composition.fiftyfour.common import past
from composition.liv_pilot.bytebook import N, records


def best_score(active, start, stop):
    # Ignore all touching-group cuts. Keep the two previous decisions in base two.
    table = {0: (0, 0)}
    for x in range(start, stop):
        new = {}
        for bits, (score, load) in table.items():
            for z in range(1 + int(x + 1 in active)):
                nxt = (2 * bits + z) % 4
                if bits % 2:
                    g, s = 3, 4
                elif z or bits == 2:
                    g, s = 1, 0
                elif x in active:
                    g, s = 2, 2
                else:
                    g, s = 0, 0
                p = (score + 6 * g - 5 * s, load + s)
                new[nxt] = max(new.get(nxt, p), p)
        table = new
    return max(table.values())


class Boundaries(unittest.TestCase):
    def test_components(self):
        stop = (2, 2, 1, 1)
        banned = {(1, 0, 0, 0), (0, 1, 1, 0), (2, 1, 1, 0), (1, 2, 1, 1)}
        words = set()

        def step(counts, prefix):
            if counts in banned:
                return
            if counts == stop:
                words.add(prefix)
            for i, c in enumerate("ABCD"):
                if counts[i] < stop[i]:
                    step(counts[:i] + (counts[i] + 1,) + counts[i + 1 :], prefix + c)

        step((0, 0, 0, 0), "")
        self.assertEqual(len(words), 52)

        def connected(w, z):
            change = [i for i in range(6) if w[i] != z[i]]
            return len(change) == 2 and change[1] - change[0] == 1

        data = sup.schedules()
        self.assertEqual(data, past(55, "boundaries")["schedules"])
        x, y = data["pair"]
        self.assertFalse(any(connected(x, w) for w in words))
        self.assertIn(y, words)
        path = data["path"]
        self.assertEqual([path[0], path[-1]], ["BACBAD", "BACDAB"])
        self.assertTrue(set(path) <= words)
        self.assertTrue(all(connected(w, z) for w, z in pairwise(path)))
        reached = {y}
        while more := {
            z for z in words - reached if any(connected(w, z) for w in reached)
        }:
            reached.update(more)
        self.assertEqual(words - reached, {x})

    def test_rounding(self):
        active = {x for x, _ in records() if x < N}
        r = sup.directories()
        self.assertEqual(r, past(55, "boundaries")["directories"])
        score, load = best_score(active, 0, N)
        self.assertEqual((score, load), (29512, 12418))
        self.assertEqual(min(active), 2)
        raw = 17 * N - (score + 5 * load) // 6
        self.assertEqual(raw, 1098845)
        for tag, lost in (("minimum", 0), ("rounded_tie", 2)):
            lengths = [raw + lost + 17 * i for i in range(3)]
            self.assertEqual(r[tag]["lengths"], [[n, (n + 7) // 8] for n in lengths])
        self.assertEqual(r["rounded_tie"]["lengths"][-1][1], 137361)

    def test_both_patches(self):
        active = {x for x, _ in records() if x < N}
        for start, A, B in past(55, "boundaries")["directories"]["replacements"]:
            group = {start}
            while new := {
                x for a in group for x in (a + 1, a + 2) if x in active - group
            }:
                group.update(new)
            left, right = min(group) - 1, max(group) + 2
            score, load = best_score(group, left, right)
            for targets, penalty in ((A, 0), (B, 1)):
                self.assertTrue(set(targets) <= group)
                short = set(targets)
                ring = {x for a in short for x in (a - 1, a, a + 1)}
                long = group - ring
                saving = 2 * len(short) + len(ring) + 2 * len(long)
                self.assertEqual(4 * len(short) + 2 * len(long), load)
                self.assertEqual(6 * (saving + penalty) - 5 * load, score)

"""Reconstruct split certificates independently, ordering each seam from the right."""

import unittest
from functools import cache
from itertools import accumulate, chain, combinations, pairwise

from composition.fiftyseven.rightsets import read
from composition.fiftysix.tailguard import palettes
from composition.sixty.movement_lift import lift, try_order


def universal(side, inventory, two):
    # Reject illegal marks directly on the sorted positions.
    def clean(q):
        return all(y - x not in inventory for x, y in pairwise(q)) and all(
            z - x >= 34 for x, z in zip(q, q[2:])
        )

    @cache
    def legal(q):
        return clean(q) or (
            two and any(clean(q[:i]) and clean(q[i:]) for i in range(1, len(q)))
        )

    def attack(q, excepted):
        @cache
        def choose(w):
            if len(w) <= 1:
                return ()
            total = sum(w) + len(w)
            for i, x in enumerate(w):
                j = total - x - 1
                if j not in q and j - 1 not in q:
                    rest = choose(w[:i] + w[i + 1 :])
                    if rest is not None:
                        return (j, j - 1, *rest)
            return None

        w = choose(side)
        if w is None:
            return False
        for h in w:
            if h in excepted:
                continue
            t = tuple(sorted((*q, h)))
            if legal(t) and not attack(t, excepted.copy()):
                return False
            excepted.add(h)
        return True

    return attack((), set())


class Placements(unittest.TestCase):
    def test_splits(self):
        data = read("movement_lift", 60)
        # Re-prove the 3-path estimates and one shortest 2-path inventory.
        self.assertFalse(universal((1, 2), {1, 2}, False))
        for b in (2, 3):
            source = data[str(b)]
            rows = list(palettes(b))
            self.assertEqual(source["palettes"], len(rows))
            G = {tuple(i + 1 for i, v in enumerate(d) if v == 0) for d, _ in rows}
            for kind in ("one", "mixed") if b == 3 else ("one",):
                self.assertEqual({tuple(v["gaps"]) for v in source[kind]}, G)
                for row in source[kind]:
                    g = row["gaps"]
                    H = sum(g) + len(g)
                    choices = row["givenShifts"]
                    self.assertEqual(
                        sorted(row["unused"] + [s for s, _ in choices]),
                        list(range(2, H - 1)),
                    )
                    required = {2: 51, 3: 39 if kind == "mixed" else H - 3}
                    self.assertGreaterEqual(len(choices), required[b])
                    tasks = set()
                    for s, m in choices:
                        u = tuple(x for x in g if (m >> (x - 1)) & 1)
                        v = tuple(x for x in g if x not in u)
                        self.assertEqual(sum(u) + len(u), s)
                        tasks.update(((u, kind == "mixed"), (v, False)))
                    if b == 3 or H == 54:
                        for side, mixed in sorted(tasks):
                            self.assertTrue(universal(side, set(g), mixed))

    def test_controls(self):
        data = read("movement_lift", 60)["deliberateDistanceCollisions"]
        for row in data:
            c = row["core"]
            with self.assertRaises(AssertionError):
                lift(c)
            g = tuple(sorted(set(range(1, 34)) - set(chain.from_iterable(c))))
            self.assertEqual(try_order(c, g), (row["path"], row["order"]))
            r = row["order"]
            if r is None:
                self.assertGreater(sum(row["contactTest"]), 1)
                continue
            self.assertEqual(sorted(chain.from_iterable(r)), list(range(1, 34)))
            sites = []
            j = 0
            for w in r:
                sites.extend(accumulate(w, initial=j))
                j = sites[-1] + 1
            self.assertEqual(j, 572)
            contacts = [i for i, k in combinations(sites, 2) if k - i == 286]
            self.assertEqual(contacts, row["antipodes"])
            self.assertLessEqual(len(contacts), 1)
            if row["path"] == "outside":
                self.assertEqual(contacts, [285])

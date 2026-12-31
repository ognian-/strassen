"""Replay physical assignments and independently price bounded first-bit edits."""

import json
import unittest
from itertools import combinations_with_replacement, product

from composition.sixty import rewriting as r

TARIFFS = {"advanced": [371, 371, 369, 367, 366], "first": [376, 376, 374, 372, 371]}


def partial(masks, first):
    ids = [m for m, x in enumerate(masks) if x]
    # At least one code must give 63. Keep all other code duplications and folds.
    costs = [
        [m.bit_count() if x >> i & 1 else 1000 for i in range(72)]
        for m, x in enumerate(masks)
    ]
    lookup = {
        (a, b): list(map(min, costs[a], costs[b]))
        for a, b in combinations_with_replacement(ids, 2)
    }
    best = [10**6] * 5
    for a in ids:
        for b in lookup.values():
            for sides in ((lookup[a, 63], b), (b, lookup[a, 63])):
                base = 0
                savings = []
                for i in range(72):
                    h = masks[first[1]] >> i & 1
                    u, v = sides[h][i], sides[1 - h][i]
                    base += u
                    if v < u:
                        savings.append(u - v)
                best[0] = min(best[0], base)
                for k, s in enumerate(sorted(savings, reverse=True)[:4], 1):
                    base -= s
                    best[k] = min(best[k], base)
    return [min(best[: i + 1]) for i in range(5)]


class Rewrites(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive = json.loads((r.DIR / "rewriting.json").read_bytes())
        cls.masks = {
            k: v["reserve"]["served_masks"]
            for k, v in json.loads((r.DIR / "upgrade.json").read_bytes()).items()
        }

    def test_edit_tariff(self):
        for k, masks in self.masks.items():
            w = self.archive[k]
            self.assertEqual(partial(masks, w["early"]), TARIFFS[k])

    def test_three(self):
        for k, w in self.archive.items():
            masks = self.masks[k]
            for field in ("three_edits", "three_touched"):
                minimum, mid, end = w["results"][field]
                books = [w["early"], mid, end]
                actual = 0
                totals = [0] * 3
                for i in range(72):
                    valid = []
                    for j, book in enumerate(books):
                        ids = [a for a, m in enumerate(book) if masks[m] >> i & 1]
                        price = min(book[a].bit_count() for a in ids)
                        totals[j] += price
                        valid.append([a for a in ids if book[a].bit_count() == price])
                    need = min(
                        (u ^ (v >> 1)).bit_count() + (v ^ (z >> 1)).bit_count()
                        for u, v, z in product(*valid)
                    )
                    actual += int(bool(need)) if field == "three_touched" else need
                self.assertEqual(actual, minimum)
                self.assertEqual(totals, [u for u, _ in w["individual"]])
                self.assertEqual(actual, 10 if k == "first" else 11)

    def test_embedded(self):
        for k, w in self.archive.items():
            masks = self.masks[k]
            got = []
            for g, h, tables in w["immutable"]:
                got.append((g, h))
                self.assertEqual(max(map(len, tables)), g)
                self.assertTrue(all(len(y) <= h for t in tables for _, y in t))
                self.assertEqual(len({b for t in tables for b, y in t}), 4)
                self.assertEqual(len({x for t in tables for b, y in t for x in y}), 8)
                costs = [0] * 3
                for i in range(72):
                    q = masks[w["early"][1]] >> i & 1
                    costs[0] += w["early"][q].bit_count()
                    a, b = min(
                        (m.bit_count(), z.bit_count())
                        for m, p in tables[q]
                        for z in p
                        if (masks[m] & masks[z]) >> i & 1
                    )
                    costs[1] += a
                    costs[2] += b
                self.assertEqual(costs, [u for u, _ in w["individual"]])
            self.assertEqual(
                got, [(5, 1), (3, 2)] if k == "first" else [(6, 1), (4, 2), (3, 3)]
            )

    def test_physical(self):
        for k, w in self.archive.items():
            m = self.masks[k]
            charge, book = w["results"]["advance_purchase"]
            new = 0
            for i in range(72):
                initial = w["early"][m[w["early"][1]] >> i & 1]
                _, added = min(
                    (x.bit_count(), (x & ~initial).bit_count())
                    for x in book
                    if m[x] >> i & 1
                )
                new += added
            self.assertEqual(new, charge)
            self.assertEqual(new, 4 if k == "first" else 3)

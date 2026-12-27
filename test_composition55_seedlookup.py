"""Audit fourth-date tables from integer masks, independent of their closure."""

import json
import unittest
from collections import Counter
from itertools import combinations
from pathlib import Path

from composition.fiftyfive._seedproof import shared, single, swap, weights
from composition.fiftyfive.seedlookup import panel
from composition.fiftyfour._lights import Lights


class Seeded(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        archive = Path(__file__).parent / "artifacts/campaign55/seedlookup.json"
        cls.records = json.loads(archive.read_text())
        cls.g = Lights()
        cls.g.H.append(
            [
                (s, (*w, j), y)
                for s, w, x in cls.g.H[-1]
                for j, y in cls.g.next[x].items()
            ]
        )

    def test_controller(self):
        g = self.g
        self.assertEqual(self.records["least_choices"], [7, 6, 5, 4])
        for family in [self.records, self.records["cheapest"]]:
            for key in ["shared", "persistent"]:
                r = family[key]
                T = {(x, j): y for x, j, y in r["table"]}
                self.assertEqual(len(T), len(r["table"]))
                visited = set()
                widths = {}
                routes = {}
                for s, x in enumerate(g.seed):
                    frontier = {x: r["start"][s]}
                    for p in sorted(g.nodes, key=int.bit_count, reverse=True):
                        if p not in frontier:
                            continue
                        c = frontier[p]
                        self.assertTrue(0 <= c < 1 << r["width"])
                        self.assertEqual(routes.setdefault((s, p), c), c)
                        if key == "shared":
                            self.assertEqual(widths.setdefault(p, c), c)
                        for j, y in g.next[p].items():
                            visited.add((c, j))
                            self.assertEqual(frontier.setdefault(y, T[c, j]), T[c, j])
                self.assertEqual(set(T), visited)
                self.assertEqual(len(routes), 6272)
                total = 0
                for d, h in enumerate(g.H):
                    decode = {}
                    costs = Counter()
                    for s, w, x in h:
                        code = r["start"][s]
                        paid = 0
                        for j in w:
                            v = T[code, j]
                            paid += (code ^ v).bit_count()
                            code = v
                        self.assertEqual(decode.setdefault(code, x), x)
                        self.assertEqual(code, routes[s, x])
                        while x:
                            j = min(g.good[x])
                            nxt = g.good[x][j]
                            self.assertEqual(
                                g.value[x] - g.value[nxt],
                                sum(max(0, g.live[x] - b) for b in (14, 15)),
                            )
                            x = nxt
                        costs[paid] += 1
                        total += paid
                    self.assertEqual(max(costs), d)
                    self.assertEqual(
                        sorted([k, n] for k, n in costs.items()),
                        r["dates"][d]["histogram"],
                    )
                self.assertEqual(total, r["total"])
                if family is self.records:
                    self.assertEqual(total, 12342 if key == "shared" else 12304)
                else:
                    self.assertEqual(total, 11736)
                    self.assertEqual(r["width"], 12 if key == "shared" else 10)

    def test_weighted_law(self):
        g, branch, _, left, _, _ = panel()
        names = {x: a for a, x in left.items()}
        traffic = Counter()
        charge = 0
        for h in g.H:
            for s, w, x in h:
                if s:
                    continue
                p = g.seed[s]
                for j in w:
                    q = p ^ (1 << j)
                    traffic[names[p], names[q]] += 1
                    charge += bool((set(names[q]) - set(names[p])) - set("hmn"))
                    p = q
                self.assertEqual(p, x)
        self.assertEqual(dict(traffic), weights(*branch))
        self.assertEqual(sum(traffic.values()), 7098)
        self.assertEqual(charge, 5868)
        f = self.records["cheapest"]["proof"]
        self.assertEqual(f["refinements"], [5918, 5875, 5868])
        for name in ("branch_9_10", "shared_11_12"):
            self.assertEqual([entry[2] for entry in f[name]], [False, True])

    def test_first_two_dates(self):
        _, (levels, incoming), _, _, _, _ = panel()
        rejected = self.records["excluded"]
        self.assertEqual(len(rejected["no_idle"]), 22)
        self.assertEqual(sum(map(len, rejected["one_value"].values())), 96)
        for z in ["", *levels[1]]:
            letters = [a for a in levels[1] if a != z]
            for centre in ["", *map("".join, combinations(letters, 2))]:
                values = single(levels, z, centre)
                rules = {}
                for depth, group in enumerate(levels):
                    hit = set()
                    for a in group:
                        if a not in values:
                            continue
                        ((code, q),) = values[a].items()
                        self.assertNotIn(code, hit)
                        hit.add(code)
                        for p, j in incoming.get(a, []):
                            ((v, u),) = values[p].items()
                            self.assertEqual(u + (code ^ v).bit_count(), q)
                            self.assertEqual(rules.setdefault((v, j), code), code)
                    self.assertEqual(
                        len(hit), len(list(combinations(levels[1], depth)))
                    )
                if z and z != "a":
                    both = shared(levels, z, centre)
                    self.assertEqual(both["ac"], {1: 1})
                    self.assertEqual(swap(swap(centre)), centre)
        # One possible double-bit value and the centre are exactly the
        # common neighbours of two distinct first nonzero settings.
        for i, j in combinations(range(8), 2):
            neighbors = {
                x
                for x in range(256)
                if (x ^ (1 << i)).bit_count() <= 1 and (x ^ (1 << j)).bit_count() <= 1
            }
            self.assertEqual(neighbors, {0, (1 << i) ^ (1 << j)})

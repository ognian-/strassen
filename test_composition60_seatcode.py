"""Independent game-by-game verification of messages split by a physical action."""

import json
import unittest
from itertools import combinations

from composition.fiftyseven.rightsets import read
from composition.sixty import seatcode, seatcode_dates


class TestSeatCode(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.main = read("seatcode", 60)
        cls.dates = read("seatcode_dates", 60)
        tab = read("walkcellsseats", 60)["tables"]
        cls.games = []
        truths = {}
        for i, x in enumerate(read("retirement", 59)["stocks"]):
            for j, k in enumerate(("hidden", "told")):
                for q, g in enumerate(x[k]):
                    C = tuple(g["minimal"])
                    if C not in truths:
                        truths[C] = [any(t & m == m for m in C) for t in range(2048)]
                    charged = truths[C]
                    if i >= 6:
                        c = None
                    elif not i or j:
                        c = j * 2 + q
                    else:
                        c = 4 + q
                    s = tab[c]["compressed"] if c is not None else None
                    cls.games.append((i, j, g, charged, c, s))

    def test_tables(self):
        self.assertEqual(len(self.games), 148)
        self.assertEqual(sum(bool(g[2]["seat_full"]) for g in self.games), 124)
        for _, _, g, p, c, s in self.games:
            self.assertEqual(sum(p), g["count"])
            self.assertFalse(g["blind_pair"])
            self.assertTrue(g["seat_pair"])
            if c is None:
                self.assertTrue(g["seat_full"])
            else:
                self.assertFalse(g["seat_full"])
                self.assertEqual(sorted(x[0] for x in g["seats"]), [0, 8, 64])
                for e, n, _ in g["seats"]:
                    flag = {0: 1, 8: 2, 64: 4}[e]
                    self.assertEqual(
                        n, sum(p[t] or not (s[t // 8] & flag) for t in range(2048))
                    )
                self.assertTrue(all(not p[t] or s[t // 8] == 7 for t in range(2048)))

    def check_game(self, game, first, suffix, seats):
        _, _, _, charged, c, s = game
        groups = {}
        for t, (a, b) in enumerate(zip(first, suffix, strict=True)):
            if not charged[t]:
                groups[a, b] = groups.get((a, b), 0) | t
        for (a, _), z in groups.items():
            self.assertFalse(charged[z])
            if s:
                self.assertTrue(s[z // 8] & seats[a][c])

    def test_physical(self):
        old = self.main["old"]
        code = [old["published"], old["flexible"], *self.main["certificates"]]
        for x, (a, b, n) in zip(
            code, [(5, 4, 16), (4, 5, 16), (3, 8, 17), (3, 6, 18)], strict=True
        ):
            groups = x["groups"]
            self.assertEqual(len(groups), a)
            self.assertEqual(max(map(len, groups)), b)
            self.assertEqual(sorted(i for row in groups for i in row), list(range(n)))
            send = bytes.fromhex(x["send_hex"])
            self.assertEqual(len(send), 2048)
            self.assertEqual([send.count(i) for i in range(n)], x["counts"])
            first = [next(j for j, G in enumerate(groups) if t in G) for t in send]
            for game in self.games:
                self.check_game(game, first, send, x["seats"])
        before, after = (bytes.fromhex(r["send_hex"]) for r in code[:2])
        self.assertEqual(
            [
                [i, b]
                for i, (a, b) in enumerate(zip(before, after, strict=True))
                if a != b
            ],
            old["changed"],
        )
        self.assertEqual(len(old["changed"]), 16)
        self.assertEqual(
            [(len(rows), max(map(len, rows))) for rows in old["further_splits"]],
            [(6, 3), (8, 2)],
        )
        self.assertEqual(sorted(map(len, old["advertised_groups"])), [1, 2, 3, 4, 6])

    def test_partial_announcements(self):
        for key in ("stock", "timing"):
            d = self.dates[key]
            first = list(map(int, d["first"]))
            self.assertEqual(len(first), 2048)
            self.assertEqual(set(first), {0, 1, 2})
            for game in self.games:
                z = game[0 if key == "stock" else 1]
                late = list(map(int, d["suffix"][d["bundle"][z]]))
                self.assertLess(max(late), 5)
                self.check_game(game, first, late, d["seats"])

    def test_certificates(self):
        Q = self.main
        for t, u in combinations(Q["clique"], 2):
            self.assertTrue(
                any(
                    not p[t] and not p[u] and p[t | u]
                    for _, _, _, p, _, _ in self.games
                )
            )
        self.assertEqual(Q["lower"]["cases"], {"A": 36, "B": 28})
        self.assertEqual(Q["lower"]["forced"][-1], [1056, None])
        self.assertEqual(Q["split"]["failed"], [[160, 35], [856, 8], [1808, 8]])
        self.assertEqual([r["maximum"] for r in self.dates["lower"]["cases"]], [23] * 6)
        for archived, mod in ((Q, seatcode), (self.dates, seatcode_dates)):
            self.assertEqual(archived, json.loads(json.dumps(mod.run())))


if __name__ == "__main__":
    unittest.main()

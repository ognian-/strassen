"""Replay each legal transposition and check the whole-interval lower bound."""

import unittest
from itertools import combinations

from composition.fiftyfour import _signed as s
from composition.fiftynine.swaps import model
from composition.fiftysix import paidbase as b
from composition.fortyseven.common import past


def height(words, yes):
    """Minimum worst depth by a bounded-depth family of solvable subsets."""
    from functools import cache

    marks = {
        sum(1 << j for j, t in enumerate(words) if t.index(i) < t.index(k))
        for i, k in combinations(words[0], 2)
    }
    goal = sum(v << j for j, v in enumerate(yes))

    @cache
    def solve(S, h):
        if S & goal in (0, S):
            return True
        if not h:
            return False
        return any(
            solve(t, h - 1) and solve(S ^ t, h - 1)
            for m in marks
            if (t := S & m) not in (0, S)
        )

    price = next(k for k in range(10) if solve((1 << len(words)) - 1, k))
    solve.cache_clear()
    return price


class Swaps(unittest.TestCase):
    def test_moves(self):
        D = past(59, "swaps")
        P, w, _, _ = b.instance()
        cases = past(57, "scans")["witnesses"]
        all_prices = []
        for (_, z, ans), (_, given, _) in zip(
            D["panels"] + [[1, 170, D["control"]]],
            cases + [[1, sorted(cases[1][1]), {}]],
            strict=True,
        ):
            target = ans["word"]
            ids = given[:]
            g = b.retime(P, [w[j] for j in ids])
            self.assertEqual(z, b.planar(P, g)["base"])
            turns = 0
            for i, k in enumerate(target):
                j = ids.index(k)
                while i < j:
                    self.assertGreater(j, 1)
                    ids[j - 1], ids[j] = ids[j], ids[j - 1]
                    g = b.retime(P, [w[t] for t in ids])
                    self.assertFalse(s.ledger(g))
                    j -= 1
                    turns += 1
            self.assertEqual(turns, ans["distance"])
            self.assertEqual(len(ans["word"]), len(g))
            self.assertEqual(ans["best"]["base"], b.planar(P, g)["base"])
            self.assertEqual(ans["nearest"], 1)
            p = ans["pairs"]
            self.assertEqual(p["upper"], p["lower"])
            all_prices.append(
                (ans["best"]["base"], p["fixed"], p["upper"], ans["distance"])
            )
            for part in p["panels"]:
                if len(part["pairs"]) <= 2:
                    continue
                bank = part["samples"]
                expected = []
                for word in bank:
                    code = sum(
                        (word.index(i) > word.index(j)) << k
                        for k, (i, j) in enumerate(part["pairs"])
                    )
                    expected.append(
                        next(t for e, n, t in part["profiles"] if e == code)
                    )
                self.assertEqual(height(bank, expected), part["upper"])
        self.assertEqual(
            all_prices,
            [
                (163, 16, 12, 6),
                (163, 16, 12, 0),
                (160, 16, 12, 0),
                (159, 16, 12, 0),
                (159, 16, 12, 0),
                (146, 16, 12, 0),
                (146, 17, 13, 5),
                (141, 17, 12, 0),
                (139, 17, 12, 0),
                (163, 16, 12, 1),
            ],
        )

    def test_full_returns(self):
        # Independent interval relaxation without an automaton of open promises.
        P, w, _, _ = b.instance()
        for r in [0, 6, 8]:
            _, idx, _ = past(57, "scans")["witnesses"][r]
            _, q, G, _, _, order = model(P, w, idx)
            n = len(idx)
            best = [n + 1] * len(q)
            best[0] = 0
            for u in order:
                for v in G[u].values():
                    best[v] = min(best[v], best[u] + 1)
                if not u:
                    continue
                for forbidden in range(3):
                    active = {u}
                    seen = {u}
                    while active:
                        z = active.pop()
                        for i, v in G[z].items():
                            if (
                                q[u][0] != q[v][0]
                                or v == n
                                or s.axis(*s.label(*w[i][1:])) == forbidden
                            ):
                                continue
                            if q[u] == q[v]:
                                best[v] = min(best[v], best[u])
                            if v not in seen:
                                active.add(v)
                                seen.add(v)
            self.assertEqual(
                best[n], 2 * past(59, "swaps")["panels"][r][2]["best"]["base"]
            )

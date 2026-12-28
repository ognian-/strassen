"""Direct set-valued replay of every chosen migration."""

import json
import unittest
from functools import cache
from pathlib import Path

from composition.fiftyfive.livechanges import corners
from composition.fiftyfour._dispatch import Station, legal


class TestShort(unittest.TestCase):
    def test_routes(self):
        D = json.loads(
            (Path(__file__).parent / "artifacts/campaign56/shortmoves.json").read_text()
        )
        names = list(map(tuple, D["addresses"]))
        p = Station()

        @cache
        def states(i, j, key):
            K = corners[i]
            Y = p.active(K)
            out = [Y]
            for move in D["scripts"][key]:
                if isinstance(move, int):
                    Y = Y ^ {names[move]}
                else:
                    a, r, t = move
                    self.assertIn((a, r), K)
                    self.assertFalse(Y & p.active({(a, r)}))
                    K = K - {(a, r)} | {(a, t)}
                    self.assertTrue(len(K) == 4 and legal(K))
                self.assertTrue(p.support(Y) <= K)
                out.append(Y)
            self.assertEqual((K, Y), (corners[j], p.active(corners[j])))
            return out

        @cache
        def errors(y):
            return p.cost(y), {e: p.cost(y - {e}) for e in y}

        for (
            prefix,
            b,
            i,
            j,
            fixed,
            d,
            old,
            n,
            q,
            stats,
            v,
            peak,
            union,
            watch,
            cost,
            fee,
            sticky,
            pay,
            first,
            key,
        ) in D["tests"]:
            path = states(i, j, key)
            self.assertEqual(len(path), n + 1)
            self.assertLessEqual(n, old)
            self.assertEqual(peak, max(errors(x)[0] for x in path))
            bad = [
                {
                    e
                    for e, h in errors(x)[1].items()
                    if h > b and (not prefix or e[1] < 246)
                }
                for x in path
            ]
            self.assertEqual(
                (union, watch, cost),
                (len(set.union(*bad)), max(map(len, bad)), sum(map(len, bad))),
            )
            self.assertEqual(d, union if fixed else watch)
            if first:
                t, u, a = first
                self.assertNotIn(names[a], bad[t])
                self.assertIn(names[a], bad[u])
                self.assertTrue(all(names[a] in path[r] for r in range(t, u + 1)))
            if (prefix, b, i, j) == (1, 1021, 2, 3):
                self.assertEqual((n, d), (79, 0))
        self.assertEqual(sum(r[7] < r[6] for r in D["tests"]), 25)
        # Earliest warning computed independently on the supplied 35-order.
        _, opt, seq, values = D["retained"]
        base = p.active(corners[1] - {(16, 343)})
        final = p.active(corners[2] - {(64, 346)})
        F = {e for e, q in errors(final)[1].items() if q > 1016}
        for letter, value in zip(seq, values, strict=True):
            base = base | {names[letter]}
            danger = {e for e, q in errors(base)[1].items() if q > 1016}
            self.assertEqual(len(danger | (F & base)), value)
        self.assertEqual((max(values), opt), (35, 35))

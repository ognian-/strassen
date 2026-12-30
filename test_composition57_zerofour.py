"""Independent mixed-width probes with the original bit-producing grammar."""

import json
import unittest
from fractions import Fraction
from pathlib import Path

from composition.fiftyfour import _lagproof as liv
from composition.fiftyseven import _runio, zerofour
from composition.liv_pilot.frames import START, VALUES, G, L


def advance(mode, current, piece):
    out = {}
    for s, cost in current.items():
        for p, _, nxt in liv.edges(mode, True, piece, s):
            out[nxt] = min(out.get(nxt, 10**8), cost + p)
    return out


def width_price(mode, data, d):
    """Suffix recurrence, free initial state, no restrictions at internal cuts."""
    states = liv.states(mode)
    v = [dict.fromkeys(states, 0) for _ in range(len(data) + 1)]
    for i in reversed(range(len(data))):
        for state in states:
            v[i][state] = min(
                p + v[i + w][nxt]
                for w in range(1, 2 + d)
                if i + w <= len(data)
                for p, _, nxt in liv.edges(mode, True, data[i : i + w], state)
            )
    return min(v[0].values())


def first_piece(mode, d, crossing):
    """Explicit width patterns legal before and after the fourth reveal."""

    def route(s, pieces):
        v = {s: 0}
        for piece in pieces:
            v = advance(mode, v, piece)
        return v

    def close(s, x, pending):
        alone = [(x,)]
        choices = [alone]
        if crossing:
            choices.append([(x, 0)])
        if pending:
            choices = [[(0,), *r] for r in choices] + [[(0, x)]]
        a = min(min(route(s, path).values()) for path in choices)
        b = min(route(START, [(0, 0, 0, x)]).values())
        return a - b

    if d:
        patterns = [([(0,), (0,)], True), ([(0, 0)], True), ([(0,), (0, 0)], False)]
    else:
        patterns = [([(0,)] * 3, False)]
    return min(
        p + max(close(s, x, k) for x in _runio.OUTCOMES[mode, d])
        for before, k in patterns
        for s, p in route(START, before).items()
    )


class MixedRuns(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).parent / "artifacts" / "campaign57" / "zerofour.json"
        cls.evidence = json.loads(path.read_text())

    def test_width_cycles_with_free_prior_knowledge(self):
        for m, expected in [(L, ["57/8", "7/2"]), (G, ["29/4", "53/16"])]:
            for d, cycles in enumerate(self.evidence[str(m)]["fixed"]):
                self.assertEqual(len(cycles), 1 if m == L else 6)
                self.assertEqual(
                    max(Fraction(r[4]) for r in cycles), Fraction(expected[d])
                )
                for labels, start, end, gain, slope, costs in cycles:
                    p = tuple(x for j in labels for x in (0, 0, 0, VALUES[j - 1]))
                    first = width_price(m, p * start, d)
                    last = width_price(m, p * end, d)
                    self.assertEqual(first, costs[start])
                    self.assertEqual(
                        last - first, gain + 5 * len(labels) * (end - start)
                    )
                    self.assertEqual(
                        Fraction(gain, len(p) * (end - start)), Fraction(slope)
                    )

    def test_disclosure_cut(self):
        for m in [L, G]:
            r = self.evidence[str(m)]["rows"]
            for d, c, indices in [(0, 0, (0, 1)), (1, 1, (3, 4)), (1, 0, (5,))]:
                first = first_piece(m, d, c)
                for i in indices:
                    self.assertEqual(first, r[i]["steps"][1][0])

    def test_disclosure_and_periods(self):
        for m, forecast in [
            (L, ["287/40", "287/40", "201/28", "147/40", "147/40"]),
            (G, ["59/8", "133/18", "651/88", "27/8", "27/8"]),
        ]:
            rows = self.evidence[str(m)]["rows"]
            self.assertEqual([r["slope"] for r in rows], forecast + 2 * [forecast[-1]])
            for r in rows:
                a, p = r["start"], r["length"]
                self.assertEqual(len(r["steps"]), a + p + 1)
                self.assertEqual(r["steps"][-1][1], r["steps"][a][1])
                self.assertEqual(r["steps"][-1][0] - r["steps"][a][0], r["gain"])
                self.assertEqual(Fraction(r["gain"], 4 * p), Fraction(r["slope"]))
        self.assertRaises(
            AssertionError, zerofour.law, [["l", 0, 0, 24, -1], ["limit"]]
        )

    def test_crossing_substitutes(self):
        # Real prices of the cheapest possible initial two- and four-byte words,
        # using true tags and both literal and residual branches.
        def cheapest(piece):
            return min(
                len(liv.word(q, True, piece, j))
                for q in range(1, 10)
                for j in range(10)
            )

        self.assertGreaterEqual(cheapest((1, 0)), 19)
        self.assertGreaterEqual(cheapest((0, 1, 0, 0)), 35)
        for x in range(1, 256):
            virtual = min(34, 5 + 2 * (256 * min(x, 55) - 23).bit_length())
            self.assertLessEqual(virtual, cheapest((0, 0, x, 0)))
        self.assertEqual(zerofour.caps(), self.evidence["simple"])
        self.assertEqual(self.evidence["simple"], [0, 0])

    def test_actual_zero_tail(self):
        for m in [L, G]:
            for z in self.evidence[str(m)]["physical_zero"]:
                prices = z["floors"]
                paths = [{START: 0}]
                for k, expected in enumerate(prices[1:], 1):
                    row = {}
                    for w in [1, 2, 4]:
                        if z["width"] >= w and k >= w:
                            for s, u in advance(m, paths[k - w], (0,) * w).items():
                                row[s] = min(row.get(s, 10**8), u)
                    self.assertEqual(min(row.values()), expected)
                    paths.append(row)
                a, p = z["start"], z["length"]
                for h in range(4):
                    self.assertEqual(
                        paths[a + p - h],
                        {s: u + z["gain"] for s, u in paths[a - h].items()},
                    )
                self.assertEqual(Fraction(z["bits_per_zero"]), Fraction(z["gain"], p))

    def test_virtual_tail_and_cover(self):
        for m in [L, G]:
            r = self.evidence[str(m)]
            self.assertEqual(len(r["upper"]), 2)
            for d, entry in enumerate(r["upper"]):
                if m == G and d:
                    self.assertEqual(entry["bound"], "18/5")
                    self.assertGreater(max(entry["reverse"]), 0)
                    self.assertLessEqual(max(entry["policy"]), 0)
                    continue
                a, p, gain = entry["zero_start_period_gain"]
                scale = entry["scale"]
                self.assertEqual(scale % 2, 0)
                self.assertLessEqual(
                    Fraction(r["rows"][2 + 4 * d]["slope"]), Fraction(entry["bound"])
                )
                self.assertLess(Fraction(entry["bound"]), [8, Fraction(15, 4)][d])
                j, k = entry["closure"]
                self.assertTrue(0 <= j < k)
                self.assertEqual(len(entry["offset_size"]), k + 1)
                self.assertLessEqual(
                    entry["offset_size"][k][0], entry["offset_size"][j][0]
                )
                self.assertEqual(len(entry["zero_rounds"]), k)
                self.assertGreaterEqual(min(entry["zero_rounds"]), 2)
                if d:
                    self.assertEqual(
                        (a, p), tuple(r["upper"][0]["zero_start_period_gain"][:2])
                    )
                    self.assertEqual(
                        Fraction(gain, scale),
                        Fraction(
                            r["upper"][0]["zero_start_period_gain"][2],
                            r["upper"][0]["scale"],
                        ),
                    )
                    continue
                for origin in liv.states(m):
                    paths = [{origin: 0}]
                    for t in range(1, a + p + 1):
                        uniform = min(paths[-1].values()) + 9 * scale
                        row = dict.fromkeys(liv.states(m), uniform)
                        for s, u in paths[-1].items():
                            row[s] = min(row[s], u + 17 * scale // 2)
                        for w in [1, 2, 4]:
                            if w <= t:
                                for s, u in paths[t - w].items():
                                    for c, _, v in liv.edges(m, True, (0,) * w, s):
                                        row[v] = min(row[v], u + scale * c)
                        paths.append(row)
                    for h in range(4):
                        self.assertEqual(
                            paths[a + p - h],
                            {s: u + gain for s, u in paths[a - h].items()},
                        )
        self.assertRaises(
            AssertionError,
            zerofour.ceiling,
            [["z", 55, 16, 328], ["u", 0, 0, 16, -1], ["limit"]],
            0,
            8,
            58,
            0,
            1000,
        )

    def test_first_piece_menus(self):
        from itertools import combinations

        for m, expected in [(L, [2, 1, 0]), (G, [1, 0])]:
            advice = self.evidence[str(m)]["advice"]
            states = {tuple(advice["start"]): 0}
            for _ in range(3):
                states = advance(m, states, (0,))
            alphabet = _runio.OUTCOMES[m, 0]
            levels = [next(s for s in liv.states(m) if s[1] == j) for j in range(1, 10)]
            vectors = set()
            for s, p in states.items():
                vectors.add(
                    tuple(
                        p
                        + max(
                            min(advance(m, {s: 0}, (x,)).values())
                            - min(advance(m, {r: 0}, (0, 0, 0, x)).values())
                            for x in alphabet
                        )
                        for r in levels
                    )
                )
            menu = advice["strategies"]
            self.assertTrue(all(tuple(v) in vectors for v in menu))
            self.assertTrue(
                all(
                    any(all(a <= b for a, b in zip(u, v, strict=True)) for u in menu)
                    for v in vectors
                )
            )
            self.assertEqual(
                [min(col) for col in zip(*vectors, strict=True)], advice["informed"]
            )
            self.assertEqual(expected, advice["regret"])
            for b, regret in enumerate(expected, 1):

                def enough(e, advice=advice, menu=menu, b=b):
                    return any(
                        all(
                            any(u[q] <= low + e for u in subset)
                            for q, low in enumerate(advice["informed"])
                        )
                        for subset in combinations(menu, b)
                    )

                self.assertTrue(enough(regret))
                self.assertFalse(enough(regret - 1))

    def test_square_strategy_by_backward_prices(self):
        # Start with a required ending parity. Prepend records at the start
        # rather than extending a state vector at the last cut.
        states = liv.states(G)
        maxima = [-1000] * 5
        for x in range(1, 88):
            for target in [0, 1]:
                v = [{s: 0 if s[1] % 2 == target else 10**6 for s in states}]
                for n in range(1, 6):
                    data = (0,) * (n - 1) + (x,)
                    row = {}
                    for s in states:
                        p = min(
                            cost + v[n - w][u]
                            for w in [1, 2, 4]
                            if w <= n
                            for cost, _, u in liv.edges(G, True, data[:w], s)
                        )
                        p = min(p, 9 + min(v[n - 1].values()))
                        if n == 1:
                            p = min(p, 8 + v[0][s])
                        if n == 3:
                            p = min(
                                p,
                                min(34, 5 + 2 * (256 * x - 23).bit_length())
                                - 9
                                + v[0][s],
                            )
                        row[s] = p
                    v.append(row)
                    floor = [
                        min(u for s, u in row.items() if s[1] % 2 == b) for b in [0, 1]
                    ]
                    for a in states:
                        amount = 0
                        q = a
                        for k in range((n - 1) // 2):
                            c, _, q = liv.edges(G, True, (0, 0), q)[1 + k % 2]
                            amount += c
                        final = liv.edges(G, True, data[-(2 - n % 2) :], q)
                        c, _, q = (
                            final[0]
                            if x == 87
                            else min(
                                final,
                                key=lambda e: (e[0], not (e[1] > 0 and e[1] % 2 == 0)),
                            )
                        )
                        hi = (3 if q[1] != 1 else -3) * target
                        for b in [0, 1]:
                            lo = (3 if a[1] != 1 else -3) * b
                            maxima[n - 1] = max(
                                maxima[n - 1],
                                5 * (amount + c - floor[b]) - 18 * n - lo + hi,
                            )
        self.assertEqual(maxima, self.evidence[str(G)]["upper"][1]["policy"])

    def test_one_more_byte_reverses_the_chart(self):
        line, square = (self.evidence[str(m)] for m in [L, G])
        a = Fraction(square["rows"][2]["slope"]) - Fraction(line["upper"][0]["bound"])
        b = Fraction(line["rows"][6]["slope"]) - Fraction(square["upper"][1]["bound"])
        self.assertGreaterEqual(a, Fraction(13, 88))
        self.assertGreaterEqual(b, Fraction(3, 40))

    def test_pair_budgets_and_integer_hole(self):
        from itertools import product

        def fits(m, budget):
            d = self.evidence[str(m)]["advice"]
            return any(
                all(
                    x - y <= z
                    for x, y, z in zip(row, d["informed"], budget, strict=True)
                )
                for row in d["strategies"]
            )

        for x, y, z in product(range(4), repeat=3):
            clause = (
                (x >= 1 or y >= 2)
                and (x >= 1 or z >= 2)
                and (y >= 2 or z >= 3)
                and (z >= 2 or y >= 3)
            )
            self.assertEqual(fits(L, [x] * 3 + [y, z] + [x] * 4), clause)
        b = [1] * 9
        b[3:5] = [0, 3]
        c = [1] * 9
        c[3:5] = [3, 0]
        self.assertTrue(fits(L, b) and fits(L, c))
        self.assertFalse(fits(L, [(2 * i + j) // 3 for i, j in zip(b, c, strict=True)]))

        for v in product(range(2), repeat=7):
            for x in range(3):
                self.assertEqual(fits(G, [0, x, *v]), all(x + 2 * y >= 2 for y in v))

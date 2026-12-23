"""Campaign XLVIII. Check proofs and certificate witnesses without sibling data."""

import json
import unittest
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, pairwise, product

from composition.campaign48 import ARCHIVE, PANELS, run
from composition.fortyeight.coherence import label, prefix_graph, trees, walk
from composition.fortyeight.common import past


def z(panel):
    return past(48, panel)


class Campaign48(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(set(PANELS), {p.stem for p in ARCHIVE.glob("*.json")})
        for panel in PANELS:
            self.assertTrue(z(panel), panel)

    def test_sign_lift(self):
        for n in (2, 3, 4, 5, 6):
            for tree in trees(0, 4):
                sizes = Counter()
                for x in product(range(n), repeat=4):
                    if x > tuple(-i % n for i in x):
                        continue
                    a, t = label(tree, x, n)
                    key = tuple(min(v, n - v) for v in x), a
                    sizes[key] += Q(1, 2 ** len(t))
                self.assertEqual(set(sizes.values()), {1})
        r = z("coherence")
        self.assertEqual(sum(m for _, m in r["bits"]), 8404 * 14)
        self.assertEqual(r["local"], [[0, 1720], [1, 1719], [2, 111]])
        self.assertEqual(len(r["fixed"]), 6)
        self.assertEqual(r["walks"]["plain14"], 1830)
        self.assertEqual(Counter(map(len, r["faces"])), {4: 3, 5: 6})

    def test_prefix_graph(self):
        r = prefix_graph()
        self.assertEqual(z("coherence")["prefix_graph"], r)
        self.assertEqual([x[1] for x in r["fibres"]], [1, 1, 2, 4, 8])

    def test_interval_reconstruction(self):
        # Every interval can be read in some tree. Recover a tuple using
        # only prefix orbits and the distances to one nonzero prefix.
        all_trees = list(trees(0, 5))
        intervals = {(i, j) for tree in all_trees for i, _, j in tree}
        intervals.update((i, i + 1) for i in range(5))
        self.assertEqual(intervals, set(combinations(range(6), 2)))
        for n in (2, 3, 4, 5, 6, 7):

            def magnitude(v, n=n):
                return min(v % n, (-v) % n)

            for x in product(range(n), repeat=5):
                if x > tuple(-v % n for v in x):
                    continue
                sums = [sum(x[:i]) for i in range(6)]
                a = next((i for i, s in enumerate(sums) if 2 * s % n), None)
                if a is None:
                    self.assertTrue(all(2 * v % n == 0 for v in x))
                    continue
                pivot = magnitude(sums[a])
                recovered = []
                for s in sums:
                    dist = magnitude(s - sums[a])
                    orbit = {s % n, (-s) % n}
                    candidates = [u for u in orbit if magnitude(u - pivot) == dist]
                    self.assertEqual(len(candidates), 1)
                    recovered.append(candidates[0])
                y = tuple((b - a) % n for a, b in pairwise(recovered))
                self.assertIn(y, (x, tuple(-u % n for u in x)))

    def test_walk(self):
        self.assertEqual(walk([(3, 4), (3, 4)], [[1], [0]], (0, 1))[2], 0)
        self.assertGreater(walk([(3, 4), (1, 6)], [[1], [0]], (0, 1))[2], 0)

    def test_cuts(self):
        r = z("cuts")
        self.assertNotEqual(*r["cut"])
        self.assertNotEqual(*r["lifted"])
        self.assertEqual(
            [x[:2] for x in r["marks"][:4]],
            [[1, 1], [150, 248], [232, 288], [288, 288]],
        )
        self.assertEqual(r["products"], [[7, 7], [8, 7]])

    def test_cubes_metric_substitution(self):
        for name in ("cubes", "substitution"):
            self.assertEqual(json.loads(json.dumps(run(name, {}))), z(name))
        r = run("metric", {})
        self.assertEqual(r["correction"], z("metric")["correction"])
        self.assertEqual(r["rank"], 12)
        self.assertEqual(r["panels"]["edges_lost"], 3)
        self.assertLess(r["error"], 1e-8)
        self.assertTrue(
            all(r["response"][i][j] < 0 for i, j in combinations(range(4), 2))
        )
        self.assertGreater(r["sensitivity"][0][0], 0.2)

    def test_splices(self):
        for j, rows in z("eml"):
            for seed, cost, tests in rows:
                by = {k: (p, d) for k, p, d, *_ in tests}
                for k in ("mask", "available"):
                    self.assertEqual(by[k], (cost, None))
                self.assertIsNotNone(by["gate42"][1])
                self.assertEqual(by["gate42"][0], cost - int(j == "1874"))
        for j, s, t in z("compiler"):
            for i, r in enumerate((s, t)):
                self.assertEqual(r["excluded"], 16)
                self.assertEqual(len(set(r["order"])), 48)
                self.assertLessEqual(sum(b[0] for b in r["bills"]), 81 + i)
                self.assertEqual(sum(b[1] for b in r["bills"]), 17)

    def test_wires(self):
        from sympy import Poly, Symbol, interpolate

        from composition.fortyeight.wires import supports

        var = Symbol("t")
        r = z("wires")
        roots = set()
        for samples in r["certificates"]:
            f = Poly(interpolate(list(enumerate(samples[:5])), var), var)
            self.assertEqual(f.eval(9), samples[5])
            self.assertNotEqual(samples[5], 0)
            roots.update(f.ground_roots())
        self.assertEqual(roots, {-1, 0, 1})
        self.assertEqual(len(r["rows"]), 10)
        self.assertEqual(sum(t[5] for _, _, rows in r["rows"] for t in rows), 8 * 2672)
        self.assertFalse(any(t[3] for _, _, rows in r["rows"] for t in rows))
        X = Counter([(0, 0), (1, 1)])
        self.assertTrue(supports(X, Counter([(2, 2)] * 2)))
        self.assertFalse(supports(X, Counter([(2, 1)] * 2)))

    def test_displacement(self):
        from composition.fortyfive.displacement import b, get, inv, solve

        name, r, f, k, order, _n, returns, *_ = b.get("boxes")["rows"][41]
        raw = b.circuits()[name]
        base = b.schedule(raw, r, f, k)[0]
        prices = []
        for m, h, (fee, bill, seq, new, _) in z("displacement")["rows"]:
            self.assertEqual(sorted(seq), list(range(74)))
            self.assertEqual(inv(seq), fee)
            self.assertTrue(
                all(i == x if i < 43 else abs(i - x) <= 4 for i, x in enumerate(seq))
            )
            seen = set(range(17))
            for i in seq:
                x, y, d = raw["ops"][order[i] - 17]
                self.assertTrue(abs(x) in seen and (d or abs(y) in seen))
                seen.add(order[i])
            date = 0
            for (t, v), (_, old) in zip(new, returns, strict=True):
                x = seq.index(abs(old) - 17)
                date = max(date, x + 1)
                self.assertEqual((t, v), (date, (x + 17) * (1 if old > 0 else -1)))
            pool = {t: w for t, w, *_ in b.shared([base[x] for x in seq], new)["trace"]}
            self.assertEqual(solve(new, pool, get("returns")["peak"])[0], bill)
            self.assertEqual(15 * m + h, bill)
            prices.append((fee, bill))
        self.assertIn((23, 0), prices)
        for q, pair in zip(
            [Q(46, 11), Q(16, 3), Q(31, 4), 16], [(23, 12), (12, 6), (6, 2), (2, 0)]
        ):
            best = min(c + q * i for i, c in prices)
            self.assertEqual({i for i, c in prices if c + q * i == best}, set(pair))

    def test_clocks(self):
        self.assertEqual(len(z("clocks")), 134)
        for _, _, _, t, _, (stats, (lo, hi, u, v, d, A, B)) in z("clocks"):
            self.assertGreater(stats[2], 0)
            self.assertEqual(Q(lo), Q(t))
            self.assertLess(Q(lo), Q(hi))
            self.assertEqual(Q(u + v, d), Q(hi))
            self.assertLess(abs(A[0][1] * B[1][1]), abs(B[0][1] * A[1][1]))
        self.assertTrue(all(q[-2] < 0 for q in z("onset")))
        self.assertEqual(json.loads(json.dumps(run("onset", {}))), z("onset"))

    def test_lifts_and_trees(self):
        A, B, C = map(set, z("lifts")["costs"])
        self.assertTrue(A & B and B & C and A & C)
        self.assertFalse(A & B & C)
        r = z("pins")
        self.assertEqual(sum(t[0] for t in r["proof"]), 130)
        self.assertEqual(min(len(p[-1]) for _, _, p in r["proof"]), 19)
        self.assertTrue(r["owners"] and all(73 in t for t in r["owners"]))
        self.assertEqual([x[2] for x in z("knots")], [6, 8, 0, 0, 0])

    def test_recovery(self):
        from composition.fortyeight.recovery import compatibility

        archive = z("recovery")
        self.assertEqual(len(archive["cores"]), 72)
        for small, d, priv, pair, group, records in archive["cores"]:
            self.assertTrue(all(not compatibility(small)[0][m] for m in (10, 18, 24)))
            self.assertEqual(group, [1, 3, 0])
            self.assertEqual({(x, w) for x, w, _ in records}, {(0, 0), (1, 0), (1, 1)})
        self.assertEqual(json.loads(json.dumps(run("recovery", {}))), archive)

    def test_geometry(self):
        from composition.fortyfive.pilots.verify import box, chord, inside
        from composition.fortysix.geometry import square

        for (m, r), end in zip(z("geometry"), [83, 70, 62, 57, 54], strict=True):
            n, (i, j, t, margin), p = r["last"]
            self.assertEqual(n + 1, end)
            self.assertEqual(sorted(map(tuple, p)), sorted(square(m, n)))
            q = p[i:] + p[:i]
            if t:
                w = (t, t) if isinstance(t, int) else t
                self.assertGreater(inside(*map(box, (q[1], w, q[3], q[2]))), 0)
                q[2] = w
            h = (
                chord(q, Q(j, 16))
                if j is not None
                else inside(*map(box, q[1:] + q[:1]))
            )
            self.assertEqual(Q(margin), h)
            self.assertGreater(h, 0)
            for a, b, (bins, delta, left) in r["intervals"]:
                self.assertEqual(a, end)
                self.assertLess(delta, 0)
                self.assertEqual(left, 0)
                end = b + 1
            self.assertEqual(end, 97)

    def test_controls(self):
        r = z("smooth")[1:]
        self.assertEqual(
            [
                (sum(x[i][2] is not None for x in r), sum(x[i][1] for x in r))
                for i in [2, 5, 9]
            ],
            [(3, 22682), (3, 44371), (3, 28086)],
        )
        self.assertFalse(any(x[8][2] is not None for x in r))
        counts = z("stock")["counts"]
        self.assertEqual(counts["joins"], counts["missing"] + counts["split collision"])
        self.assertEqual(z("split")["counts"]["exchange"], 35704)

    def test_pricing(self):
        self.assertEqual([x[1] for x in z("dispatch")], [10, 0, 10, 10])
        self.assertEqual(len(z("exchange")["cache"]), 28)
        self.assertEqual(z("meta")["crossing"], 12)
        self.assertEqual(z("jets")["shared"], 0)
        self.assertEqual(len(z("rdic")["fresh"]), 117)
        self.assertEqual(sum(row[3] == 32 for row in z("rdic")["fresh"]), 2)
        self.assertTrue(all(t[-1] == 1 for t in z("rotations")))
        self.assertEqual(len(z("rival")["cuts"][1]), 3)
        self.assertEqual([r[2] for r in z("collatz")["rows"]], [126462, 126500])
        self.assertEqual(sum(t[1] for t in z("walsh")), 576)
        self.assertTrue(all(p[0] == p[1] for p, _, _ in z("walsh")))


if __name__ == "__main__":
    unittest.main()

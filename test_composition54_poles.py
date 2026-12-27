"""Independent finite controls for Mellin profiles, exact cover prices and paid readout."""

from collections import Counter
from decimal import Decimal as D
from decimal import localcontext
from itertools import combinations, combinations_with_replacement
from math import prod
from unittest import TestCase

from composition.fiftyfour._clockbook import pay
from composition.fiftyfour._principal import SENSORS, N, bounds, exact, lists
from composition.fiftyfour.polecuts import labels
from composition.fortyseven.common import past


class Moments(TestCase):
    def test_bounds_and_symbols(self):
        for x in range(1, 13):
            a, b = bounds(x)
            with localcontext() as c:
                c.prec = 90
                v = D(x).ln() * D(N)
                self.assertLessEqual(D(a), v)
                self.assertLessEqual(v, D(b))
                for j, k in SENSORS:
                    if not k or j == 0:
                        continue
                    p = exact((x,), j, k)
                    alt = sum(d * prod(D(z).ln() for z in g) for g, d in p.items())
                    self.assertLess(abs(alt - D(x) ** j * D(x).ln() ** k), D("1e-70"))

    def test_floor_obligations(self):
        for row in past(54, "principal")["rows"]:
            n = row["size"]
            self.assertEqual(len(lists(n)), row["profiles"])
            obligations = row["minimal"]
            masks = [m for m, u, v in obligations]
            self.assertFalse(any(x & y in (x, y) for x, y in combinations(masks, 2)))
            for m, u, v in obligations:
                self.assertEqual(len(u), len(v))
                self.assertLessEqual(len(v), n)
                self.assertEqual(
                    m,
                    sum(
                        1 << l
                        for l, (j, k) in enumerate(SENSORS)
                        if exact(u, j, k) != exact(v, j, k)
                    ),
                )
            if n <= 3:
                rows = list(
                    zip(*(labels(lists(n), j, k)[0] for j, k in SENSORS), strict=True)
                )
                for u, v in combinations(rows, 2):
                    m = sum(1 << p for p, (x, y) in enumerate(zip(u, v)) if x != y)
                    self.assertTrue(any(x & m == x for x in masks))

    def test_paid_visits(self):
        p = past(54, "principal")
        r = past(54, "poleprices")
        for t, g in zip(p["rows"], r["rows"]):
            family = [x[0] for x in t["minimal"]]
            for mode, d, curve in g["curves"]:
                for limit, (cost, words, _) in enumerate(curve):
                    self.assertEqual(
                        cost,
                        sum(
                            mask.bit_count() if mode in ("prefix", "separate") else 1
                            for mask in words
                        ),
                    )
                    for f in family:
                        self.assertGreaterEqual(
                            sum(
                                (mask & f).bit_count()
                                if mode == "separate"
                                else int(bool(mask & f))
                                for mask in words
                            ),
                            d,
                        )
                    for mask in words:
                        hits = [s for i, s in enumerate(SENSORS) if mask >> i & 1]
                        j, k = hits[-1]
                        self.assertLessEqual(j, limit)
                        if j and mode in ("prefix", "separate", "whole"):
                            self.assertEqual(hits, [(j, q) for q in range(k + 1)])
                        if j and mode == "whole":
                            self.assertEqual(j, k)
            for m in (1, 2):
                v = pay(family, m, "prefix", 1)
                self.assertEqual(v, g["curves"][6][2][m])
        # Every size-three or smaller multiset of four arbitrary
        # normalized positions, with repetitions and up to one lie.
        family = [a[0] for a in p["rows"][-1]["minimal"]]
        for n in (1, 2, 3):
            for picks in combinations_with_replacement((11, 12, 13, 14), n):
                self.assertTrue(any(sum(x >> j & 1 for j in picks) < 3 for x in family))

    def test_fixed_minima(self):
        X = lists(6)
        panels = past(54, "polemenus")["results"][-1]["panels"]
        names = past(54, "polecuts")["trials"][-1]
        with localcontext() as c:
            c.prec = 80
            # Recompute the paid prefix via logarithms rather than the series.
            marks = {}
            for i, t in {tuple(p) for W in panels for p in W}:
                power = names["ranges"][i]
                j, k = SENSORS[i]
                lo = 0 if j and k else len(X[0])
                v = [0]
                for x in range(1, 13):
                    v.append(
                        D(min(x, k))
                        if not j
                        else D(x) ** j * (D(x).ln() ** k if k else 1)
                    )
                marks[i, t] = [
                    int((sum(v[x] for x in u) - lo) * D(2) ** (t - power)) for u in X
                ]
        self.assertEqual(len(panels), 22)
        for word in panels:
            obs = list(zip(*(marks[tuple(w)] for w in word), strict=True))
            self.assertEqual(sum(d for i, d in word), 24)
            self.assertEqual(len(set(obs)), len(X))
            for m in range(len(word)):
                weaker = {(*v[:m], v[m] >> 1, *v[m + 1 :]) for v in obs}
                self.assertLess(len(weaker), len(X))

    def test_policy(self):
        results = past(54, "poleadaptive")["trials"]
        self.assertEqual([x["worst"] for x in results], [4, 8, 12, 14, 17, 18])
        for r in results:
            X = lists(r["size"])
            displays = [labels(X, j, k)[0] for j, k in SENSORS]
            bits = "".join(f"{z:08b}" for z in bytes.fromhex(r["choices"]))
            ids = [int(bits[i : i + 6], 2) for i in range(0, 6 * (len(X) - 1), 6)]
            leaves = Counter()
            stack = [(list(range(len(X))), {}, 0)]
            reads = 0
            while stack:
                u, depths, b = stack.pop()
                if len(u) == 1:
                    leaves[b] += 1
                    continue
                q = ids[reads]
                reads += 1
                w = displays[q]
                p = depths.get(q, 0)
                V = 0
                for i in u:
                    V |= w[i] ^ w[u[0]]
                t = 53 - V.bit_length()
                self.assertGreater(t, p)
                self.assertLessEqual(t, 52)
                kids = [[i for i in u if ((w[i] >> (52 - t)) & 1) == v] for v in (0, 1)]
                for a in sorted(kids, key=len):
                    stack.append((a, depths | {q: t}, b + t - p))
            self.assertEqual(len(X) - 1, reads)
            self.assertEqual(dict(leaves), dict(r["cuts"]))
            self.assertEqual(sum(k * v for k, v in leaves.items()), r["body_bits"])
            self.assertEqual(len(bits) % 8, 0)
            size = len(bits)
            if r["first_net"]:

                def price(k, F=r["fixed"], B=r["worst"], total=size):
                    return (k * F + 7) // 8 - (k * B + 7) // 8 - total // 8

                self.assertGreater(price(r["first_net"]), 0)
                self.assertTrue(all(price(k) <= 0 for k in range(r["first_net"])))

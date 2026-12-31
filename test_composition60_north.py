"""Independent short censuses, certificate checks and physical witness replays."""

from itertools import combinations, product
from math import factorial, prod
from unittest import TestCase

from composition.fiftynine.ringshift import bit, family, itinerary, rise, solve, strip
from composition.fiftyseven.choicesbase import past
from composition.sixty.north_scale import site
from composition.sixty.north_strip import reduced


class North(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = past(60, "north")

    def test_quarter_shifts(self):
        for record in self.data["one_day"]["grid"][:4]:
            n = record["n"]
            vectors = [set() for _ in range(4)]
            for w in product(range(4), repeat=n):
                if not itinerary(w, (), 4, 0):
                    continue
                for k, options in enumerate(
                    [[(4, s) for s in (-1, 0, 1)], [(4, 0), (5, 0)]]
                ):
                    v = [
                        (u, bool(itinerary(w, (u,), a, b)))
                        for a, b in options
                        for u in range(4)
                    ]
                    vectors[k].add(tuple(t for _, t in v))
                    vectors[k + 2].add(tuple(t and not (u & w[-1] & 1) for u, t in v))
            self.assertEqual(list(map(len, vectors)), record["surfaces"][0]["classes"])
        a, b, v, _ = self.data["one_day"]["committed"][1]["tie"]
        self.assertEqual([a, b, v], [[0, 0], [2, 0], [0]])
        self.assertTrue(itinerary(a, v, 3, 0))
        self.assertIsNone(itinerary(b, v, 3, 0))

    def test_sparse_splits(self):
        count = 0
        for row in self.data["separation"]["series"]:
            b = row["b"]
            j, k, q, n = row["lengths"]
            B = 4 << b
            self.assertLessEqual(n, 11 * b + 300)
            self.assertEqual(
                [p for p, _, _ in row["separated"]], list(range(-1 << b, 1 << b))
            )
            for p, l, R in row["separated"]:
                self.assertEqual(l % 2, R % 2)
                self.assertEqual(l % 2, 1)
                # P=(3/2)^q R/2^k, P+N=(1-l/2^j)(3/2)^(k+q).
                D = 1 << (j + k + q)
                a = (R * 3**q) << j
                z = ((1 << j) - l) * 3 ** (q + k) - a
                self.assertLess(4 * p * D, (8 * D - 9 * z) * B)
                self.assertLess((8 * D - 9 * z) * B, (9 * a - 8 * D) * B)
                self.assertLess((9 * a - 8 * D) * B, 4 * (p + 1) * D)
                count += 1
        self.assertEqual(count, 126)

    def test_positive_starts(self):
        word, *samples = self.data["separation"]["lift"]
        n = len(word)
        self.assertEqual(n, 269)
        for k, (A, B, r) in enumerate(samples):
            self.assertEqual(B - A, 4**n)
            for x in (A, B):
                for i, h in enumerate((word if k != 2 else [0] * n) + [0]):
                    lo, hi = (
                        (-128, 128)
                        if i < n
                        else [
                            (0 - 128, 128 - 32),
                            (32 - 128, 128 + 1),
                            (32 - 128, 128 - 32),
                        ][k]
                    )
                    # Infer the radius directly from the integer band.
                    from math import isqrt

                    z = isqrt(x + 1) // 2
                    ok = [
                        u
                        for u in (z - 1, z, z + 1, z + 2)
                        if u % 4 == h
                        and (256 * u - hi) ** 2 < 128**2 * (x + 1) < (256 * u - lo) ** 2
                    ]
                    self.assertEqual(len(ok), 1)
                    if i == 0:
                        self.assertEqual(ok, [r])
                    if i < n:
                        for _ in range(2):
                            self.assertEqual(x % 2, 1)
                            x = (3 * x + 1) // 2

    def test_short_receivers(self):
        for row in self.data["strips"][:2]:
            n = row["n"]
            cuts = list(product(range(5), repeat=n))
            for pair in row["series"]:
                p = pair["p"]
                brute = reduced(m for c in cuts for m in family(strip(c), p))
                self.assertEqual(list(brute), pair["each"]["masks"])
                for name in ("each", "joint"):
                    d = pair[name]
                    F = tuple(d["masks"])
                    cost, roots = bit(F)
                    self.assertEqual([32 * cost, roots], [d["price"], d["roots"]])
                    passes = []
                    points = strip([0] * n), strip([4] * n)
                    for x in range(1 << (5 * n)):
                        works = not any(m & x == m for m in F)
                        if name == "joint":
                            Z = {P[j] for j in rise(x) for P in points}
                            self.assertEqual(works, solve(tuple(sorted(Z)), p) >= 0)
                        if works:
                            passes.append(x)
                    self.assertEqual(len(passes), d["accepted"])

    def test_all_degrees(self):
        for row in self.data["strips"]:
            n = row["n"]
            for pair in row["series"]:
                for mode in ("each", "joint"):
                    data = pair[mode]
                    self.assertTrue((6 in set(rise(data["used"]))) == (n >= 3))
                    d, m, *extra = data["degree"]
                    placements = extra or [[0] * n, [4] * n]
                    V = {strip(c)[i] for i in rise(m) for c in placements}
                    self.assertEqual(
                        solve(tuple(sorted(V, reverse=True)), pair["p"]), d
                    )
                    self.assertFalse(any(y & m == y for y in data["masks"]))
                    if n == 4:
                        self.assertEqual((data["depth"], data["alternating"]), (20, 1))

    def test_fifth_digit(self):
        examples = [
            (3, "joint", 27244, 2060, (101, 106, 141, 146, 246)),
            (4, "each", 911982, 526350, (96, 101, 106, 246, 281)),
        ]
        weights = [
            (980, -1305, 1740, -1421, 6),
            (8526, -18130, 9657, -111, 58),
        ]
        for (n, mode, old, u, X), W in zip(examples, weights, strict=True):
            low, high = self.data["strips"][n - 1]["series"][3:5]
            self.assertEqual(low[mode]["degree"][:2], [12, old])
            self.assertEqual(u & old, u)
            self.assertIn(u, high[mode]["masks"])
            placements = [(0, 0, 2, 0)] if n == 4 else [(0, 0, 0), (4, 4, 4)]
            nodes = dict(strip(c)[j] for c in placements for j in rise(u))
            c = {
                w * prod(x - y for y in X if y != x) for x, w in zip(X, W, strict=True)
            }
            self.assertEqual(len(c), 1)
            self.assertEqual(c.pop() % 3125, 0)
            v = sum(w * nodes[x] for x, w in zip(X, W, strict=True))
            self.assertEqual(v % 3125, 2500)

    def test_digit_certificates(self):
        D = self.data["digits"]
        for marked, name in enumerate(("plain", "marked")):
            total = 0
            for row in D[name]:
                t, cert = row[0], row[-1]
                orders = cert["modes"]

                def common(ids, orders=orders, marked=marked):
                    rows = []
                    for i in ids:
                        seq = orders[i]
                        cuts = seq[:4] if marked else seq
                        rows.append((strip(cuts), seq[4:]))
                    word = 0
                    for k in range(16):
                        nodes = set()
                        for T, V in rows:
                            nodes.update(T[j] for j in V if j is not None)
                            nodes.update(T[(0, 1, 2, 8)[i]] for i in rise(k))
                        if solve(tuple(sorted(nodes)), 4) < 0:
                            word |= 1 << k
                    return word

                self.assertEqual(common(range(len(orders))), row[3 if marked else 2])
                self.assertEqual(
                    sorted(i for G in cert["cover"] for i in G),
                    list(range(len(orders))),
                )
                for G in cert["cover"]:
                    self.assertEqual(common(G), t)
                self.assertEqual(len(cert["cover"]), len(cert["clique"]))
                for i, j in combinations(cert["clique"], 2):
                    self.assertNotEqual(common([i, j]), t)
                total += len(cert["cover"])
            self.assertEqual(total, (7, 15)[marked])
        self.assertEqual(
            D["plain"][0][2],
            sum(int((i & 5) == 5 or (i & 14) == 14) << i for i in range(16)),
        )

    def test_lower_certificates(self):
        ledger = self.data["long"]
        self.assertEqual(ledger["labels"], (5**5 - 16) * 1024)
        self.assertEqual(
            [len(ledger[k]) for k in ["active", "inactive", "unit"]], [40, 19, 10]
        )
        for r, i, j, t, h, k, _ in ledger["unit"]:
            cross = (site(r, i, 0), site(r, j, 4))
            for a, b in product(range(5), repeat=2):
                if t == h and a != b:
                    continue
                M = (site(t, 2, a), site(h, k, b))
                self.assertLess(solve(M + cross, 4), 0)
                for c in range(5):
                    self.assertGreaterEqual(
                        solve(M + (site(r, i, c), site(r, j, c)), 4), 0
                    )

    def test_two_digit_change(self):
        d = past(60, "north_scale")
        self.assertEqual(len(d["units"]), 50)
        for k, r, i, m, deg in d["second"] + d["deep"]:
            U = site(r, i, 0), site(r, i, 4), site(m, 2, 0)
            self.assertEqual(solve(U, k + 1), deg)
            self.assertLess(solve(U, k + 2), 0)
            self.assertEqual((r // (5**k)) % 5 != 0, True)

    def test_long_degree(self):
        d = past(60, "north_height")
        self.assertEqual(d["charts"][12], [13, 54, 53, 53, 53, 53])
        self.assertEqual(
            [a[:3] for a in d["early"]],
            [[p, 5 * p - 3, 10 * p - 3] for p in range(1, 6)],
        )
        for example in d["high"]:
            p = example["p"]
            D = example["degree"]
            self.assertEqual(len(example["zeros"]), D)
            self.assertTrue(factorial(D) % 5**p)
            self.assertFalse(factorial(D + 3) % 5**p)
            if p == 76:
                continue
            entries = [example["active"], *example["zeros"]]
            self.assertEqual(len({r for r, i, c in entries}), D + 1)
            grid = [site(*z) for z in reversed(entries)]
            self.assertEqual(solve(tuple(grid), p), D)

    def test_degree_loss(self):
        from math import comb

        from composition.sixty.north_drop import decision

        D = past(60, "north_drop")
        self.assertEqual(
            [x[-2] for x in D["degree"] if x[-2] < 5 * x[1] - 1],
            [98, 123, 123, 223, 623],
        )
        for p, k, mu, cap, coeff, d, W in D["degree"]:
            self.assertEqual(d, decision(p))
            self.assertEqual(len(W), k - (mu > cap))
            if p == 153:
                continue
            for i, t in enumerate(W):
                x = 1
                for j, u in enumerate(W):
                    if i != j:
                        x *= 5 * (t - u)
                self.assertNotEqual(x % (5**p), 0)
                if i == 0:
                    self.assertFalse(x % (5**cap))
                    self.assertTrue(x % (5 ** (cap + 1)))
            if p not in (23, 24):
                continue
            # One digit at a time instead of the doubling inverse.
            for a, val in zip((1, 3), coeff, strict=True):
                s = 0
                for j in range(100):
                    for c in (0, 4):
                        if (site(a, 2, c)[0] - j) % 5:
                            continue
                        r = a
                        b = 5
                        for _ in range(1, p):
                            r = next(
                                t
                                for t in range(r, r + 5 * b, b)
                                if (site(t, 2, c)[0] - j) % (5 * b) == 0
                            )
                            b *= 5
                        s += (-1) ** (99 - j) * comb(99, j) * (r**3)
                self.assertEqual(s % (5**p), val)

    def test_digits(self):
        from composition.sixty.north_digits import degree
        from composition.sixty.north_drop import decision

        D = past(60, "north_digits")
        self.assertEqual(
            [x[0] for x in D["lost"]],
            [23, 29, 30, 54, 60, 122, 147, 153, 216, 309, 465, 621, 777],
        )
        self.assertEqual(sum(len(row) for m, row in D["period"]), 32)
        self.assertEqual(D["mod25"], [20, 1, 5])
        for p in range(1, 56):
            self.assertEqual(degree(p), decision(p))
        # Count six consecutive high exponents independently for every prefix.
        for m, row in D["period"]:
            n = 0
            for a in range(32, 38):
                k = m * 5**a
                s = (k - 1) * 5
                x = k - 1
                v = 0
                while x:
                    x //= 5
                    v += x
                p = k + v
                n += sum(degree(p + t) == s + 3 for t in (0, 1))
            self.assertEqual(n, len(row))

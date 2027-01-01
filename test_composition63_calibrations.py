from fractions import Fraction as Q
from itertools import combinations, product
from unittest import TestCase

from composition.fiftyfour._reserve import TABLE, P
from composition.fiftynine.pentagon import phi, residual
from composition.sixtyone.calibrations import old
from composition.sixtyone.displaced49 import (
    J,
    S,
    W,
    base,
    incidence,
    interior,
    outer,
    phase,
    sparse,
    tau_set,
)
from composition.sixtythree.calibrationsmotion import game
from composition.sixtythree.calibrationsstock import quote
from composition.sixtytwo.calibrationsboth import R, relocate
from composition.sixtytwo.calibrationsboth import S as S_walsh


def data(name):
    return old(63, "calibrations" + name)


class Agreements(TestCase):
    def test_motion(self):
        rows = data("motion")
        a, b, c = rows["jets"]
        self.assertEqual([x[-1][-1] for x in a[1][-4:]], [24, 0, 0, 0])
        self.assertEqual([x[-1][-1] for x in b[1][-4:]], [22, 14, 0, 0])
        self.assertTrue(all(not v[-1][0] for v in c[1]))
        self.assertEqual(len(rows["flags"]), 14)
        for *_, (r, s, t, u, v, w) in rows["flags"]:
            self.assertTrue(r < s < u < t < v < w)
        # From 000 each announced double is legal in one budget but no pair in both.
        G = (1 << 3, 1 << 6)
        self.assertTrue(game(3, 7, 7, 2, G, "after")[0] & 1)
        self.assertFalse(game(3, 7, 7, 2, G, "before")[0] & 1)

    def test_loss(self):
        for label, n in (("A", 16100), ("C", 349489)):
            row = data("loss")[label]
            self.assertEqual(sum(m for d, m, _ in row["front"]), n)
            for d, _, r in row["front"]:
                if not d:
                    self.assertEqual(label, "C")
                    continue
                _, _, depths, _, empty, other, prices = r
                pos = depths.index(1)
                self.assertEqual(
                    [a - b for a, b in zip(other, prices[pos], strict=True)], d
                )
                self.assertTrue(0 < d[1] <= d[0] <= d[2])
                self.assertEqual(
                    other,
                    [
                        min(x)
                        for x in zip(
                            empty,
                            *[q for k, q in enumerate(prices) if k != pos],
                            strict=True,
                        )
                    ],
                )
            for tag in (0, 1):
                self.assertEqual(
                    sum(
                        m
                        for keys, m, _ in row["common"]
                        if keys[0] == tag and not keys[-1]
                    ),
                    3463 if label == "C" else 0,
                )

    def test_dihedral(self):
        z = data("dihedral")
        self.assertEqual([x[:2] for x in z["diagonal"]], [[0, 0], [9, 9]])
        self.assertEqual(len(z["wins"]), 1)
        for side in z["stars"]:
            self.assertEqual(max(len(w) for entry in side for w in entry), 1)
            self.assertEqual(
                {a for entry in side for w in entry for a in w}, set(range(5))
            )
        for i, j, u, v, *_ in z["diagonal"]:
            # Modify one factor per product and ask the original residual engine.
            from composition.fiftynine.pentagon import pairs

            def signed(w, index, signs):
                X, Y = relocate(w, z["orders"][index], phi)
                seq = tuple(w[k] for k in z["orders"][index])
                for e, sgn in zip(pairs(seq), signs, strict=True):
                    for t, b in zip(e, sgn, strict=True):
                        for row in X:
                            row[t] = row[t] * b
                return X, Y

            bad = residual(signed(R, i, u), signed(S_walsh, j, v))
            self.assertEqual(bool(bad), bool(i))
            self.assertFalse(any(all(k < 5 for k in point[:4]) for point in bad))

    def test_signed_triangle(self):
        # If the remaining private columns fill their hyperplane,
        # no weight-three restriction annihilates the private hyperplane.
        for signs in product((1, -1), repeat=6):
            for take in combinations(range(6), 3):
                w = [s if j in take else 0 for j, s in enumerate(signs)]
                self.assertGreater(
                    len({(a * b) % 3 for a, b in zip(signs[2:], w[2:], strict=True)}), 1
                )
        for a, b, c, d in product((1, -1), repeat=4):
            if a * d != b * c:
                self.assertFalse(any((a, b) == (s * c, s * d) for s in (1, -1)))

    def test_readback(self):
        z = data("edge")
        for r, _, v in z["oneside"]:
            self.assertEqual(r, 13)
            self.assertEqual(min(Q(row[0]) for row in v), 14)
        for i, rec in enumerate(z["banks"]):
            B = old(61, "displaced49")
            _, _, _, main, _ = (B["fixed"] + [B["variable"]])[i]
            g = main["witness"][-1]
            H = (
                [x for x, v in interior(tau_set[i])]
                if i < 5
                else [outer(*phase(*S[j], k, 1)) for j, k in ((0, 1), (0, 2), (1, -2))]
            )
            rows = [outer(x, y, 16) for x, y in product(base, base + H)] + incidence(
                rec["physical"]
            )
            self.assertEqual(len(rec["peaks"]), 80)
            self.assertTrue(all(rec["parity"]))
            self.assertFalse(sparse(rec["parity"], rows))
            for (p, d), r in zip(rec["targets"], (4, 1), strict=True):
                outercoef = [r - 1, 2 * r - 3, r - 2, 2 * r - 6]
                expected = outer(
                    sparse([6 * a for a in outercoef], W), sparse(g, J), 16
                )
                self.assertEqual(sparse(d, rows), expected)
                self.assertEqual(p[1:].count(0), 1)
                for j, q in enumerate(rec["parity"]):
                    v = [
                        Q(a * q - d[j] * b, 6 * q)
                        for a, b in zip(d, rec["parity"], strict=True)
                    ]
                    self.assertEqual(v[j], 0)
                    self.assertTrue(
                        all((u * rec["multiplier"]).denominator == 1 for u in v)
                    )
                    self.assertLessEqual(sum(map(abs, v)), Q(rec["peaks"][j][0]))
            mx, cap, include, bound = rec["lower"]
            self.assertEqual(bound, 14 * sum(mx[j] for j in include) - 4 * cap)
            self.assertGreater(bound, 100)

    def test_standby(self):
        from composition.fiftyseven.calibrations_spares import ann, extend

        ledgers = old(62, "calibrationsmoves")["rights"]
        for (start, listed, menus), L in zip(data("rows"), ledgers, strict=True):
            for system, t in zip(TABLE["systems"], listed, strict=True):
                self.assertEqual(
                    [i for i, row in enumerate(system) if row[-1] and i not in start], t
                )
                self.assertEqual([i for i in t if P[i] <= 3613], [31, 34])
            for (kit, c, fail, other), mask in zip(menus, (L[0], L[2]), strict=True):
                system = TABLE["systems"][1]
                verified = set()
                for Y, x, repl in fail:
                    n = ann([system[i] for i in Y])
                    T = tuple(
                        i
                        for i, row in enumerate(system)
                        if i not in start
                        and i != x
                        and P[i] <= 3613
                        and sum(a * b for a, b in zip(row, n, strict=True))
                    )
                    self.assertFalse(set(T) & set(kit))
                    masks = extend(tuple(Y))
                    self.assertEqual(T, tuple(i for i in T if masks >> i & 1))
                    verified.add(T)
                    self.assertIn(x, kit)
                    if repl:
                        j, s, t = repl
                        self.assertIn(j, Y)
                        self.assertIn(s, [*kit, 34])
                        self.assertIn(t, [*kit, 34])
                        self.assertEqual(len({s, t, x}), 3)
                self.assertEqual(sum(m for k, m in c if k != 1), len(fail))
                self.assertEqual(len(fail), 10)
                self.assertEqual(verified, {tuple(t) for t in mask[2][1] if t != [34]})
                self.assertTrue(all(set(t) & set(mask[3]) for t in verified))
                self.assertTrue(
                    all(not all(set(t) & {i} for t in verified) for i in range(35))
                )

    def test_stock(self):
        for p, a, b, free, fixed in data("stock"):
            self.assertEqual(a, quote(p, free))
            self.assertEqual(b, quote(p, fixed))
            for j, (x, y) in enumerate(zip(free, fixed, strict=True)):
                self.assertLessEqual(len(set(x[2])), j + 1)
                self.assertLessEqual(len(set(y[2])), j + 1)
                self.assertLessEqual(
                    x[0] + p * x[1] if p else x[1], y[0] + p * y[1] if p else y[1]
                )

    def test_phase(self):
        for i, k, books, panels in data("phase"):
            for counts, proof in panels:
                self.assertTrue(
                    all(not booking or book for (booking, book), count in counts)
                )
                for cap, rec in proof.items():
                    if cap.isdecimal():
                        self.assertEqual(rec[0], sorted(rec[0]))
                        for h, n in zip(rec[1], rec[2], strict=True):
                            self.assertEqual(
                                n,
                                sum(
                                    1 << l
                                    for l in {
                                        t[0] for j, t in enumerate(books) if h >> j & 1
                                    }
                                ),
                            )

    def test_tail_and_initial(self):
        rows = data("stock")
        low, middle = (
            [x + p * y for x, y, *_ in menus] for p, _, _, menus, _ in rows[:2]
        )
        for j, k in product(range(1, 5), range(6, 13)):
            for t in (Q(0), Q(3, 751)):
                L = [(1 - t) * x + t * y for x, y in zip(middle, low, strict=True)]
                val = (
                    (k - 5) * L[j - 1]
                    + (5 - j) * L[k - 1]
                    - (k - j) * (middle[4] - 753292 * t)
                )
                self.assertGreaterEqual(val, 0)
                self.assertEqual(val == 0, t > 0 and (j, k) == (4, 6))
        for j, ((b, z, *_), (B, Z, *_)) in enumerate(
            zip(rows[-1][-2], rows[-2][-2], strict=True), start=1
        ):
            if j == 5:
                continue
            for n, m in ((b, z), (B + 1024 * (Z - z - 1) + 4 * int(Z > z + 1), z + 1)):
                slope = m - 737518 + (j - 5) * 5
                gap = n - 749632 + 1754 * slope - (j - 5) * 546
                self.assertTrue(slope >= 0 and gap >= 0 and gap + slope > 0)

    def test_interval(self):
        from composition.sixtythree.calibrationsreturn import prune

        H = data("return")
        self.assertEqual(len(H["labels"]), 51)
        R = H["polygons"]
        for V in R:
            self.assertEqual(prune(V), V)
            self.assertTrue(all(c % 4 == 2 * (s % 2) for c, s in V))

        def win(t):
            x = [min(c + (t - 2) * s for c, s in row) for row in R]
            return min((x[j] - x[4]) / (4 - j) for j in range(4)) > max(
                [Q(0)] + [(x[4] - x[j]) / (j - 4) for j in range(5, 12)]
            )

        self.assertFalse(win(Q(2)))
        self.assertTrue(win(Q(3)))
        for a, b in H["wins"]:
            self.assertFalse(win(Q(a)))
            self.assertTrue(win((Q(a) + Q(b)) / 2))
            self.assertEqual(win(Q(b)), Q(b) == 3)

    def test_fractional_coefficients(self):
        # Independent substitution in both lower equations, keeping every term
        # through order h. Use rational values and y-adic divisibility.
        a, n, S, r, k, lam, mu, g, rho, q, u = map(
            Q, (3, 4, 6, 2, 2, 3, 7, -4, 5, 11, 4)
        )
        beta = 2 - 4 * g / k
        for h, y in product((3, 4), (Q(19), Q(23))):
            w0 = a * y**h / (lam * k**h)
            W = lam * k**h * y ** (4 - h) / a + w0 * q / a**2
            if h == 4:
                W += mu * k**3 * y / a
            w = y**4 / W
            for z in (rho, rho + 1):
                x = (y * (n + S * y) - w * (g + z * y)) / k
                if h == 4:
                    ell = Q(5)
                    L = (
                        lam * (n**4 + 4 * k * S * x * n**2 + 2 * k**2 * S**2 * x**2)
                        + mu * x * (n**3 + 3 * k * S * x * n)
                        + beta * a * x**3
                        + ell * x**4
                    )
                    J = (
                        (q / k**4 + lam * (2 - ell)) * n**4
                        - 4 * lam * a * rho * n**3
                        - lam**2 * k**4 * S**4
                        + lam * mu * k**3 * S**3 * n
                        + a * g * (4 * lam * k * S * n * n + mu * n**3) / k
                    )
                    P = 16 * r * r * a * lam * k**4
                    D = 16 * r * r * a * mu * k**3
                    Q2 = 16 * r * r * q - u**2
                else:
                    p, m, j, v = map(Q, (1, -2, 7, 9))
                    L = lam * (n**3 + 3 * k * S * x * n) + v * x * x
                    J = (
                        lam * n**3 * (beta * a - v)
                        + a * g * lam * n**3 / k
                        + q * n**4 / k**4
                    )
                    P = a * n * p * x + a * m * x * x
                    D = (
                        16 * r * r * a * lam * k**3
                        - a * n * n * p / k
                        - a * (S * p + n * m / k) * x
                        + a * j * x * x
                    )
                    Q2 = (
                        16 * r * r * q
                        - u * u
                        + g * a * n * p / k
                        - lam
                        * k**3
                        * (
                            (2 * n * S * m + n * n * j) / k**2
                            - S * (S * p + n * m / k) / k
                        )
                    )
                delta = (
                    x**3 * (x + 2 * w) * (a + w) ** 2 / w - a * x ** (4 - h) * L - w * J
                )
                price = (
                    16 * r * r * (a * a - w * w) * W - u * u * w - P - D * y - Q2 * w
                )
                self.assertEqual(
                    delta.numerator % int(y) ** (h + 1) == 0, h == 3 or z == rho
                )
                self.assertEqual(price.numerator % int(y) ** (h + 1), 0)

    def test_clean_negative_response(self):
        # Exhaust the small oriented tree. Strahler height counts a surviving
        # complete binary embedding, independently of literal branch lengths.
        words = list(map("".join, product("01", repeat=4)))
        P = sorted({w[:j] for w in words for j in range(1, 5) if w[j - 1] == "1"})
        masks = [sum(1 << i for i, w in enumerate(words) if w.startswith(p)) for p in P]
        from functools import cache

        @cache
        def h(mask, n=16):
            if not mask:
                return -1
            if n == 1:
                return 0
            x, y = h(mask & ((1 << (n // 2)) - 1), n // 2), h(mask >> (n // 2), n // 2)
            return max(x, y) + int(x == y)

        for k in (2, 3):
            seen = 0
            for picks in combinations(masks, (1 << k) - 1):
                cells = [65535]
                for z in picks:
                    cells = [c for t in cells for c in (t & ~z, t & z) if c]
                if max(h(c) for c in cells) != 4 - k:
                    continue
                seen += 1
                n = 1 << (4 - k)
                self.assertEqual(cells[0] & 1, 1)
                self.assertTrue(
                    any(
                        (cells[0] >> j) & ((1 << n) - 1) == (1 << n) - 1
                        for j in range(0, 16, n)
                    )
                )
            self.assertGreater(seen, 0)

    def test_new_reader(self):
        z = data("reader")
        self.assertEqual(
            [(n, k, r[3].get("boot_cross")) for n, k, r, *_ in z["late"]],
            [
                (n, k, v)
                for n, v in ((512, 3), (2048, 4))
                for k in (n // 3, 3 * n // 4, n)
            ],
        )
        for n, k, r, *w in z["late"]:
            self.assertLessEqual(r[0], 2 * n)
            if w:
                self.assertTrue(w[-1][2])
                self.assertEqual(r[-1][0], w[-1][-1][0])
                self.assertLessEqual(w[-1][0], 2 * n + 3)

    def test_loans(self):
        for i, k, mark, records in data("lend"):
            self.assertEqual(len(records), 78)
            for m, j, F, E, D, u, v in records:
                if [m, j] == mark:
                    self.assertTrue(
                        any(all(t[h] >= 20 for t in F + D) for h in range(2))
                    )
                for pool, proof, fee in [
                    (E, u, 238 if [m, j] == mark else 398),
                    (D, v, 398),
                ]:
                    if len(proof) == 1:
                        self.assertTrue(all(t[proof[0]] >= 20 for t in F + pool))
                        continue
                    a, b, extra, base = proof
                    self.assertGreaterEqual(min(a, b), 0)
                    self.assertGreaterEqual(extra, 1435)
                    self.assertGreaterEqual(base, 8 * 1435 + fee)
                    self.assertTrue(
                        all(
                            c + a * (x - 20) + b * (y - 20) >= extra for x, y, c in pool
                        )
                    )
                    self.assertTrue(
                        all(
                            c + a * (x - 19) + b * (y - 19) + 7 * extra >= base
                            for x, y, c in F
                        )
                    )
        summary = data("phase")
        self.assertEqual(
            sum(sum(n for k, n in counts) for _, _, _, P in summary for counts, _ in P),
            2892,
        )
        self.assertEqual(
            sum("root_needed" in report for _, _, _, P in summary for _, report in P), 6
        )
        self.assertFalse(
            any(
                "booking_interior" in report or "book_interior" in report
                for _, _, _, P in summary
                for _, report in P
            )
        )

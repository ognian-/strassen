"""Independent checks for shared replies, capacities and paid actions."""

import unittest
from itertools import product
from math import comb, factorial

from composition.fiftyfive.stopaddress import games
from composition.fiftysix._datescope import books, instance, replay
from composition.fortyseven.common import past


class SharedTests(unittest.TestCase):
    def test_deadlines(self):
        rows = past(63, "choicesroot")
        self.assertEqual(len(rows), 28)
        self.assertEqual([x[:4] for x in rows], [[i, 280, 210, 0] for i in range(28)])
        self.assertEqual(rows[-1][4], 30797283)
        group = list(games())[:2]
        for i, k in enumerate((16, 17)):
            _, A, V, _ = group[i]
            z = 7 - i
            old = (
                past(62, "choicesfix")["tree"]
                if i == 0
                else past(58, "choicesprefix")[1][1][0][2]
            )
            self.assertEqual(
                replay(V, A, old, books([z] * len(A), [z - 3] * len(A), 2), 2)[0], k
            )
        # Compare the optimized one-question elimination to explicit
        # completions over many small residual sets on the actual shape.
        _, A, V, _T = group[1]
        clients, n = instance(V, A)

        def intersect(X):
            a = (1 << n) - 1
            for z, w in X:
                a &= z
            return a

        for start in range(0, len(V) - 25, 5):
            X = clients[start : start + 25]
            U = X[::9]
            mask = [0, 0]
            Q = (1 << 28) - 1
            for i in range(n + 1):
                if i < n and not (intersect(U) >> i & 1):
                    continue
                N = U if i == n else [(z, w) for z, w in X if not (z >> i & 1)]
                for b in [0, 1]:
                    p = Q
                    for z, w in N:
                        p &= w if not b else ~w
                    mask[b] |= p
            direct = []
            for j in range(28):
                if all(
                    not any(w >> j & 1 == b for z, w in U)
                    or intersect(U + [(z, w) for z, w in X if w >> j & 1 == b])
                    for b in (0, 1)
                ):
                    direct.append(j)
            self.assertEqual(mask[0] & mask[1], sum(1 << j for j in direct))

    def test_physical_copies(self):
        raw = past(62, "choicesrelay")
        data = past(63, "choicesdouble")
        for mode, (_, witnesses, short) in data["repeats"].items():
            self.assertEqual(
                [len(s) for _, s in short[:3]], [0, 0, 8 if mode == "price" else 4]
            )
            for k, charges, N in witnesses:
                self.assertEqual(N, 2 * k + 2 if mode == "price" else 3 * k)
                for name in ("scripts", "loops"):
                    seen = {}
                    for row, v in raw[name]:
                        t = tuple(row) if mode == "audit" and name == "scripts" else v
                        weight = sum(
                            (a ^ (q < 0)) * abs(q) for a, q in zip(row, charges)
                        )
                        for y in range(
                            max(0, weight - k + 1), min(weight, N - k + 1) + 1
                        ):
                            self.assertEqual(seen.setdefault(y, t), t)
        self.assertEqual(
            [sum(q[5] for q in t[-1]) for t in data["gaps"]], [0, 1, 8, 47]
        )

    def test_booking_prices(self):
        for h, a, counts, price, *_ in past(63, "choicesodd"):
            self.assertEqual(
                price,
                sum(counts[1:]) * factorial(h + 1)
                + (comb(h, 2) + h * (h + 1)) * factorial(h - 1),
            )
        for mode, p, j, force, kind, costs in past(63, "choicesnames"):
            if mode == "exposed":
                target = (
                    [(346, 2), (353, 1)] if force else [(346, 3), (347, 2), (353, 1)]
                )
            elif p == 8:
                target = [(328, 1)]
            else:
                target = [(360, 3 if kind == "support" else 2), (362, 1)]
            self.assertEqual([(t, len(y)) for t, y in costs], target)

    def test_early_bills(self):
        d = past(63, "choicesonline")
        self.assertEqual([a[2][0] for a in d["strategy"]], [False, True, False])
        self.assertEqual([p[1] for p in d["visits"]], [True, True])
        self.assertEqual([x[-1] for x in d["lex"]], [2, 6])
        slopes = past(63, "choicesorders")
        for j, k in enumerate((3138, 2998)):
            t = slopes[j]["plans"][5]
            self.assertEqual(t[:3], [0, 2, True])
            self.assertEqual(t[3][0], k)
            self.assertEqual(sum(r[0] for r in t[3][-1][2:4]), [885, 983][j])

    def test_horizon(self):
        d = past(63, "choicesroute")
        self.assertEqual(d["late"], 755)
        for h, mix, spans, W, P in d["common"]:
            for k, n, bill, m, b in spans:
                self.assertEqual(n, 58 + 2 * ((k - 14) // 2))
                self.assertEqual(bill, 632 + 26 * (n - 27) - (8 if k % 2 else 22))
                if h != k:
                    self.assertEqual(m, h + 20 + int(not mix and h % 2 == 0))
                    self.assertGreater(b, m)
            self.assertEqual(sum(P), spans[0][2])
            self.assertEqual(max(P), 26)

    def test_priority(self):
        D = past(63, "choicespolicy")
        self.assertEqual(sum(r[1] is not None for r in D["small"]), 33)
        for mask, j, *rest in D["order"]:
            self.assertEqual(bool(j is None), len(mask) == 6)
            if j is not None:
                self.assertEqual(sorted(rest[-1]), [1, 2, 3])
        self.assertEqual(
            [
                sum(z.bit_count() for z in p)
                for p in past(63, "choicesonline")["strategy"][0][2][1]
            ],
            [144, 54, 30, 18, 0],
        )

    def test_periodic(self):
        Q = 1000000007
        found = []
        for q, j, r, n, k, w, *z in (
            past(63, "choicesperiod")
            + past(63, "choicesperiodfine")
            + past(63, "choicesperiodtail")
        ):
            if j < 0:
                continue
            found.append(q)
            t, x, C = z
            self.assertEqual(len(t), 3 * q - 2 * q // 3)
            self.assertEqual(len(C), r)
            # Directly check carry integrality and independent columns by
            # incremental elimination in a different order modulo 101.
            basis = {}
            for i, c in enumerate(C):
                self.assertEqual(sum(c), 4 * q * ((n + r - 1 - i) // r))
                v = c[:]
                for h in range(len(x) - 1, -1, -1):
                    a = v[h] % 101
                    if not a:
                        continue
                    if h in basis:
                        v = [(u - a * b) % 101 for u, b in zip(v, basis[h])]
                    else:
                        basis[h] = [(u * pow(a, -1, 101)) % 101 for u in v]
                        break
                else:
                    self.fail("dependent repeated charges")
            for h, y in enumerate(x):
                self.assertEqual((y - sum(f * c[h] for f, c in zip(t, C))) % Q, 0)
            self.assertEqual(sum(x), sum(f * sum(c) for f, c in zip(t, C)))
            self.assertEqual(len([v for v in x if v % Q]), r)
        self.assertEqual(sorted(found), list(range(2, 16)))

    def test_appointments(self):
        r = past(63, "choicesretime")
        self.assertEqual(r["changes"], 16438)
        self.assertEqual(r["records"], 8057)
        self.assertEqual(len(r["pairs"]), 335)
        self.assertEqual(sum(v for i, a, b, v, t, e in r["pairs"]), 8057)
        self.assertEqual(sum(t for i, a, b, v, t, e in r["pairs"]), 71764)
        self.assertEqual(len({(a, b) for i, a, b, *_ in r["pairs"]}), 335)

    def test_reservations(self):
        D = past(63, "choicescalendar")
        old = [w for w, t in past(61, "choicesexpiry")["paid"]["original"]]
        self.assertEqual([v[7][2] for v in D["eighth"]], [[773907], [772635]])

        def price(held, U):
            words = {0: 0}
            for w in set(U):
                for v, k in list(words.items()):
                    u = old[w] | v
                    words[u] = min(words.get(u, 65), 1 + k)
            paid = 0
            for w in held:
                paid |= old[w]
            return len(held) + min(
                k + 64 - (v | paid).bit_count() for v, k in words.items()
            )

        for t, U, V, links, N, P, results in D["bookings"]:
            self.assertTrue(all(i in r for i, r in zip(P, links)))
            for H, b, m, M, c in results:
                self.assertEqual(price(H, U), b)
                self.assertLessEqual(m[0], c[0])
                self.assertGreaterEqual(M[0], c[0])
                cost = []
                for i in range(len(U)):
                    R = [w for k, w in zip(P, V) if k != i]
                    cost.append(price(H, U[:i] + U[i + 1 :]))
                    if not R:
                        cost.append(price(H, []))
                    for j in range(len(R)):
                        cost.append(price(H, R[:j] + R[j + 1 :]))
                self.assertEqual(c[0], max(cost))
            if t == 43:
                self.assertEqual(price([], [r for r in U if r != 61]), 58)

    def test_one_date_tag(self):
        D = past(62, "choicesrelay")
        for mode in ("price", "audit"):
            for n in (1, 2):
                count = 0
                for t, c in product(range(4), product(range(2), repeat=4)):
                    V = sorted([*range(4)] + [t] * (n - 1))
                    seen = {}
                    ok = True
                    for name in ("scripts", "loops"):
                        for W, b in D[name]:
                            y = tuple(W) if mode == "audit" and name == "scripts" else b
                            for i in range(len(V)):
                                U = V[:i] + V[i + 1 :]
                                msg = (
                                    name,
                                    U.count(t),
                                    sum(W[j] ^ c[j] for j in U if j == t),
                                    sum(W[j] ^ c[j] for j in U if j != t),
                                )
                                if seen.setdefault(msg, y) != y:
                                    ok = False
                    if ok:
                        count += 1
                        self.assertIn(t, [1, 2])
                self.assertEqual(count, 16 * (n - 1))

    def test_one_version(self):
        def word(f):
            Q = 1009
            x = [0] * 3
            R = [[0] * 3 for _ in x]
            for t in range(25):
                G = {}
                for i, t0 in enumerate(x):
                    v = 2 if i == 0 else 1
                    q, y = divmod(t0 + f[t % 3] * v, Q)
                    self.assertTrue(y)
                    G.setdefault(q, []).append(
                        (y, [u + v * (j == t % 3) for j, u in enumerate(R[i])])
                    )
                x = []
                R = []
                for q in sorted(G):
                    e = G[q]
                    high, m = divmod(sum(w for w, d in e), Q)
                    self.assertTrue(m)
                    low = len(e) - 1 - high
                    x.extend([q * Q] * low + [q * Q + m] + [(q + 1) * Q] * high)
                    R.extend(
                        [[0] * 3] * low
                        + [[sum(s) for s in zip(*(d for w, d in e))]]
                        + [[0] * 3] * high
                    )
            return x, R

        x, R = word([3, 96, 121])
        self.assertEqual(x, [1888, 2134, 3030])
        self.assertEqual(R, [[30, 28, 26], [5, 4, 6], [1, 0, 0]])

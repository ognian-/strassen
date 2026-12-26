"""Independent labeled permutations, query trees, and the archive of repairs."""

from itertools import permutations, product
from unittest import TestCase

from composition.fiftyfour._clauses import (
    Table,
    catalog,
    combine,
    contains,
    decoder,
    pack,
    read,
    recover,
    unpack,
    unpack_words,
)
from composition.fiftyfour._counttree import depth, panel
from composition.fiftyfour._cutcounts import Prefixes, exhaustive
from composition.fiftyfour._tworange import positions
from composition.fiftyfour.common import past
from composition.fiftyfour.countpanels import channels
from composition.fiftyfour.overlap import audit
from composition.fiftythree._expiry import PAY, actual, physical
from composition.thirtytwo.returns import solve


def arrangements(l, h, r):
    for p in permutations(range(l, h + 1)):
        if all(abs(l + i - x) <= r for i, x in enumerate(p)):
            yield tuple((l + i, x) for i, x in enumerate(p))


def best_sets(rows):
    # Enumerate placements within each tie by subset recursion, retaining
    # every maximal literal set among partial assignments for the same subset.
    S = {0}
    for t in sorted({s for s, v in rows}):
        slots = [i for i, (u, v) in enumerate(rows) if u == t]
        avail = [abs(rows[j][1]) - 17 for j in slots]
        R = {0: S}
        for j in slots:
            P = {}
            for M, labels in R.items():
                for h, y in enumerate(avail):
                    if M >> h & 1:
                        continue
                    a = sum(
                        1 << (i + j)
                        for i in [j, j + 1]
                        if i < 16 and rows[i][0] - 1 <= y + 8
                    )
                    L = P.setdefault(M | (1 << h), set())
                    for x in labels:
                        q = x | a
                        if not any(z & q == q for z in L):
                            L.difference_update({z for z in L if z | q == q})
                            L.add(q)
            R = P
        S = next(iter(R.values()))
    return S


class TwoWindows(TestCase):
    def setUp(self):
        self.T = Table()
        self.A = catalog(past(54, "rangebook"))
        self.V = past(54, "rangevalid")["valid"]

    def test_literal_permutations(self):
        _, _, _, peak, pool = physical()
        for w in [
            ((57, 59, 1), (65, 67, 1)),
            ((49, 51, 2), (64, 66, 2)),
            ((54, 56, 1), (66, 69, 1)),
        ]:
            target = combine(self.T, [k for k, u, p, m in self.A if contains(w, u)])
            S = set()
            prices = []
            for a, b in product(*(arrangements(*q) for q in w)):
                v = actual(positions(a + b))
                S.update(best_sets(v))
                prices.append([solve(v, pool, peak + c - 2)[0] for c in (2, 3)])
            highs = {q for q in S if not any(q & z == q and q != z for z in S)}
            self.assertEqual(highs, {unpack(q) | 7 for q in self.T.extremal(target)[1]})
            paid = [
                tuple(z for z, j in r)
                for u, r in past(54, "overlap")["permissions"]
                if contains(w, u)
            ]
            self.assertEqual(tuple(map(min, zip(*paid))), tuple(map(min, zip(*prices))))

    def test_all_deletions_and_physical_witnesses(self):
        B = past(54, "twoblocks")
        self.assertEqual(sum(r[1] for r in B["patterns"]), 1112529)
        self.assertEqual(sum(len(x["prices"]) > 1 for x in B["classes"]), 158)
        self.assertEqual(sum(sum(1 for _ in decoder(v)) for v in B["classes"]), 2287858)
        for k in (0, 4, 32, 458, 496, 523):
            w = next(u for u, n, h, z in B["patterns"] if h == k)
            row = B["classes"][k]
            f, b, h = next(decoder(row))
            # Pick the own representative for every late pair.
            neg = unpack(f) & ~sum(2 << (2 * j) for j in range(5, 15))
            self.assertEqual(pack(neg), f)
            self.assertEqual(f & ~h, 1 << b)
            asks = [(i, j) for i, j in PAY if neg >> (i + j) & 1]
            self.assertIsNone(read(self.A, self.V, w, iter(asks)))
            need = [(i, j) for i, j in PAY if (unpack(h) | 7) >> (i + j) & 1]
            j0, v, order = read(self.A, self.V, w, iter(need))
            self.assertTrue(contains(w, self.A[j0][1]))
            self.assertEqual(v, actual(positions(self.A[j0][3])))
            self.assertTrue(all(v[i][0] <= abs(v[order[j]][1]) - 8 for i, j in need))
            self.assertTrue(
                all(
                    order.index(o) in range(16) and v[o][0] == v[i][0]
                    for i, o in enumerate(order)
                )
            )
            self.assertTrue(h in unpack_words(row["accept"], 3))

    def test_retentions(self):
        D = past(54, "overlap")
        R = {tuple(k): v for k, v in D["winners"]}
        self.assertEqual(len(D["permissions"]), 725)
        schedules = {}
        for w, Q in D["permissions"]:
            for c, (price, j) in enumerate(Q, 2):
                _k, u, _p, m = self.A[j]
                self.assertTrue(contains(w, u))
                if j not in schedules:
                    schedules[j] = actual(positions(m))
                rows = schedules[j]
                path = R[c, j]
                self.assertEqual(audit(rows, path, c)[0], price)
                self.assertEqual(
                    sorted(rows),
                    sorted([r[0], x] for r, (x, j) in zip(rows, path, strict=True)),
                )
        for v in D["controls"]:
            self.assertEqual([[k for k, p, t in r] for m, r in v], [[78, 76], [77, 74]])

    def test_public_word(self):
        T = past(54, "slotcounts")
        self.assertEqual(len(T["cases"]), 602)
        self.assertEqual(sum(n for (f, k, q, d), n in T["permissions"] if q > d), 20343)
        self.assertEqual(sum(n for (f, k, q, d), n in T["permissions"] if f), 16344)
        row = past(54, "twoblocks")["classes"][496]
        Y = channels(recover(row, self.T))
        s = T["cases"][369]
        self.assertEqual(s["peak"], [5, 5, 4])
        self.assertEqual(len(Prefixes(14).solve(Y)[2]), 8)
        self.assertIsNone(panel(14, Y[0], 9, 3)[0])
        for x in range(1 << 14):
            z = s["totals"][x.bit_count()]
            if isinstance(z, list) and z[3] is not None:
                self.assertEqual(depth(z[3], x)[1], Y[0] >> x & 1)
        for n in range(2, 7):
            G = Prefixes(n)
            for i in range(1, n):
                for v in ([G.bits[i] ^ G.bits[0]], [G.bits[i], G.bits[0]]):
                    self.assertEqual(len(G.solve(v)[2]), exhaustive(n, v))

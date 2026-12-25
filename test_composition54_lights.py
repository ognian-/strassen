"""Independent costs and response verification on every charged history."""

from collections import Counter, defaultdict
from itertools import combinations
from unittest import TestCase

from composition.fiftyfour.common import past
from composition.fiftythree._readiness import Gates


class Lights(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = Gates()
        cls.letters = dict(past(54, "latched")["labels"])
        cls.next = defaultdict(list)
        for x, j, y in cls.g.edges:
            cls.next[x].append((j, y))
        cls.history = [[(i, x, ()) for i, x in enumerate(cls.g.seed)]]
        for _ in range(3):
            cls.history.append(
                [(s, y, (*w, j)) for s, x, w in cls.history[-1] for j, y in cls.next[x]]
            )

    def check(self, Q, read):
        worst = 0
        for H, B in zip(self.history[1:], Q["queries"]):
            table = {q: t for q, _, t in B}
            seen = {}
            for s, x, w in H:
                c = Q["init"][s]
                flips = 0
                state = self.g.seed[s]
                for j in w:
                    state ^= 1 << j
                    t = read(c, j, state)
                    flips += (c ^ t).bit_count()
                    c = t
                self.assertEqual(x, state)
                self.assertEqual(seen.setdefault(x, c), c)
                h = table[c]
                asked = 0
                while h[0] != "run":
                    i = h[1]
                    if h[0] == "do":
                        self.assertIn(i, self.g.good[x])
                        x ^= 1 << i
                        h = h[2]
                    else:
                        asked += 1
                        h = h[-2] if self.g.ready[x] >> i & 1 else h[-1]
                for i in h[1]:
                    self.assertIn(i, self.g.good[x])
                    x ^= 1 << i
                self.assertEqual(0, x)
                worst = max(worst, flips + 8 * asked)
        self.assertEqual(
            Q["price"], worst + Q["width"] + 8 * int(len(set(Q["init"])) > 1)
        )

    def test_entire(self):
        D = past(54, "latched")
        self.assertEqual([len(x[2]) for x in D["shared"]], [1, 6, 17, 33])
        changes = {(r, j): v for r, j, v in D["patches"]}
        self.assertEqual(len(changes), 12)
        for W, Q in [(D["weights"], D["certificate"]), *D["linear"]]:
            P = changes if W is D["weights"] else {}
            self.check(
                Q,
                lambda z, i, x, W=W, P=P: (
                    z ^ W["a" if i == 23 else self.letters[i]] ^ P.get((z, i), 0)
                ),
            )

    def test_raw(self):
        L = past(54, "rawlamps")
        for i, j, c, t, (a, b), (x, y) in L["helpers"]:
            self.assertTrue((self.g.ready[x] ^ self.g.ready[a]) == 1 << i)
            self.assertTrue((self.g.ready[y] ^ self.g.ready[b]) >> j & 1)
            self.assertEqual(self.g.ready[x] & ~(1 << i), c)
            self.assertTrue((t, y) in self.next[x] and (t, b) in self.next[a])
        for P in L["cuts"]:
            self.assertEqual(P["size"] + sum(v for k, v in P["rejected"]), 2**15)
            for _, S, _, Q in P["best"]:
                self.check(
                    Q,
                    lambda z, i, x, O=S[0]: sum(
                        ((self.g.ready[x] >> v) & 1) << j for j, v in enumerate(O)
                    ),
                )

    def test_normalization(self):
        from functools import reduce
        from operator import xor

        U = past(54, "toggles")
        self.assertEqual(len(U["normal"]), 8)
        for w, (x, y, i, l, small, counts) in U["normal"]:
            a = dict(zip(U["columns"], [0, 1, 2, 4, 8, 16, *w]))
            self.assertEqual({q for q, d in small}, {a[x], a[y]})
            self.assertEqual(a[x], a[{"h": "m", "k": "o"}[x]])
            for R in U["words"]:
                seen = Counter()
                for s, n in R:
                    seen[reduce(xor, map(a.get, s), 0)] += n
                self.assertLessEqual(max(seen.values()), 2)
        for k in range(1, 4):
            self.assertEqual(len(list(combinations(range(6), k))), [0, 6, 15, 20][k])
        self.assertTrue(all(row[-1] == 0 for row in U["gray"]))

    def test_full_table(self):
        D = past(54, "seedbills")
        for V in [D["two"], D["three"], past(54, "sixtyfour")]:
            Q = V["certificate"]
            T = {(c, j): v for c, j, v in V["table"]}
            M = dict(zip(self.g.seed, Q["init"]))
            replay = 0
            for x in sorted(self.g.nodes, key=int.bit_count, reverse=True):
                for i, y in self.next[x]:
                    v = T[M[x], i]
                    self.assertLess(v, 1 << Q["width"])
                    self.assertEqual(M.setdefault(y, v), v)
                    replay += 1
            self.assertEqual((len(M), replay), (4129, 17679))
            self.check(Q, lambda z, i, x, T=T: T[z, i])
        self.assertEqual(past(54, "sixtyfour")["bounds"][0][-1], False)
        L = past(54, "doublegate")
        self.assertEqual(len(L["cases"]), 55)
        self.assertEqual(L["totals"][11:], [24, 0, 0, 0])

    def test_antipodes(self):
        U = past(54, "seedbills")["antipodal"]
        T = {(r, i): v for r, i, v in U["table"]}
        self.assertEqual(set(U["initial"]), {0, 127})
        for d, (G, H) in enumerate(zip(U["cuts"], self.history)):
            R = {}
            bill = []
            for s, x, w in H:
                c = U["initial"][s]
                f = 0
                for j in w:
                    v = T[c, j]
                    f += (c ^ v).bit_count()
                    c = v
                self.assertLessEqual(f, d)
                bill.append(f)
                self.assertEqual(R.setdefault(c, x), x)
            self.assertEqual(sorted(R.items()), list(map(tuple, G[-1])))
            self.assertEqual(sum(bill), G[4])
            if d == 3:
                self.assertEqual((len(R), len(set(R.values()))), (114, 95))
